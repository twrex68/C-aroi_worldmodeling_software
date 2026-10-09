"""
q_ocean_v20.py -- the ocean heat-flux convergence field, with the SINK now solved rather
than assumed.

WHAT CHANGED FROM v19. The sink was an exponential kernel in distance from the mouth. Distance
is not how a sea warms: water goes where the circulation takes it and cools as it goes, and a
kernel in distance has no way to know that a sea cannot end up warmer than the water feeding
it. v19 put 15.2% of sea cells above their own 8.45 C inflow, peaking at 19.8 C.

The sink shape and amplitude now come from sea_temperature_v20.py, which solves each basin's
temperature with the inflow as a Dirichlet condition at the mouth and the overturning limb
added to the velocity field as a potential flow. The convergence is then

    C = B_sea * (theta - T_local)    [W/m2]

which is a PREDICTION of how much heat the circulation can actually deliver, not an input. At
B_sea = 15 W/m2/K it totals 1.27 PW against the sill hydraulics' 1.23 -- two independent
chains agreeing to 3%, with B_sea inside Earth's 15-30 W/m2/K range for winter marginal seas.
The delivered heat used here is the SOLVED one, because it is the one that respects the bound.

WHY THIS EXISTS. Up to v16 the overturning heat was bolted onto the SST field after the EBM
had already solved. Three things were wrong with that:

  1. DOUBLE COUNTING. The EBM's diffusion term D already carries the planet's entire poleward
     heat transport. Adding an ocean drift on top means the total at 56N is larger than the
     EBM assumed, so D -- and the temperature profile the whole chain rests on -- is
     inconsistent with the ocean the chain later builds.
  2. NO COMPENSATION. Heat delivered to the seas has to come from somewhere. The model took
     it from nowhere.
  3. HARD SECTOR EDGES. The warming was applied basin-uniform, giving 9.58 C steps between
     adjacent cells at the sea walls -- an infinite gradient that L6 precipitation would have
     turned into rectangular artifacts and L7 into rectangular biomes.

All three are fixed by building the convergence field properly and handing it to the EBM as a
source term rather than to the SST as an afterthought.

CONSTRUCTION.
  SINK (+, convergence): each sea receives its drift heat, distributed by great-circle
    distance from its MOUTH, decaying with the length scale over which a current actually
    sheds its heat:

        L = rho c_p h v / B_eff

    A strip of warm water of thickness h moving at v carries rho c_p h v ThetaT per unit width
    and loses B_eff ThetaT per unit width per unit length, so it cools by 1/e over L. This is
    DERIVED per sea from its own thermocline depth and poleward layer-mean speed, not assumed.
    The first version used a flat 1,500 km guess, which is far shorter than the physics gives
    and left Maris -- at the far end of its sea from the mouth -- with essentially no warming
    at all (+2.98 C at L/P's coast beside the mouth, -0.12 C at Maris).
  SOURCE (-, divergence): the water came from somewhere, and it came from where water is
    actually flowing poleward. The deficit is spread over ocean equatorward of the walls
    weighted by the poleward component of the surface flow, max(v_surf, 0).
  CONSTRAINT: the two are scaled so the global area integral is exactly zero. Nothing is
    created; the field only moves heat around.

A NOTE ON WHERE THE COMPENSATION LANDS. An earlier pass charged the whole deficit to the
polar ocean next door and got 9.9 C of cooling, which would have frozen it solid. That was
the wrong region. The drift draws on the subtropical gyre, which is replenished from the
tropics, so the deficit spreads over ~143 M sq mi and costs ~1.5 C -- which is how Earth
behaves: the AMOC warms the North Atlantic ~+5 C without visibly cooling the tropics.
"""
import json, os, sys
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

sys.path.insert(0, "/tmp/claude-0/-home-claude/cf538d4c-b292-51e8-abc5-489e3d3bc618/scratchpad")

NROW, NCOL = 2625, 5250
R_M = 6530.0 * 1.60934 * 1000.0
RHO_W, CP_W, B_EFF = 1027.0, 3990.0, 3.1
B_SEA = float(os.environ.get("B_SEA", "15.0"))   # damping INSIDE a polar marginal sea
SILL_M, TAU_RES_YR = 427.0, 3.0   # sill crest; residence time for the inflow layer
RING_LAT, POLAR_RING = 56.0, 75.0
# DECAY_KM is now derived per sea; see the header.
SECT = [(35.0, 115.0, 45.0, 75.0, "Marisian Sea"),
        (180.0, 250.0, 200.0, 230.0, "Torithic Sea"),
        (310.0, 30.0, 330.0, 355.0, "Sironian Sea")]

print("=" * 78)
print("Q_OCEAN v20 -- zero-sum ocean heat-flux convergence")
print("=" * 78)

land = np.load("g9_land_v11b.npy"); ocean = ~land
LAT = np.linspace(90 - 90 / NROW, -90 + 90 / NROW, NROW)
LON = np.linspace(0, 360, NCOL, endpoint=False)
CA = (R_M**2) * np.radians(360.0 / NCOL) * (
    np.sin(np.radians(LAT + 90.0 / NROW)) - np.sin(np.radians(LAT - 90.0 / NROW)))
AREA = np.broadcast_to(CA[:, None], (NROW, NCOL))

def lonband(a, b):
    return ((LON >= a) & (LON <= b)) if b > a else ((LON >= a) | (LON <= b))

rep = json.load(open(os.environ.get("OVR", "sst_overturning_v17_report.json")))
by_sea = {s["sea"]: s for s in rep["seas"]}
TH = np.load(os.environ.get("THERMO", "l4_thermocline_v19.npz"))
SEAT = np.load(os.environ.get("SEATEMP", "sea_temperature_v20.npz"))["warming"].astype(np.float64)
v_surf = TH["v_surf"].astype(np.float64)

# ---- spherical distance from each mouth ---------------------------------------------------
def smooth_sphere(F, sigma_km):
    """Gaussian smoothing with a LATITUDE-SCALED kernel, so the footprint is the same ground
    area at every latitude. A fixed pixel kernel on a lat/lon grid smooths 1/cos(lat) too far
    in longitude -- a factor of two at 60 deg."""
    out = np.zeros_like(F, dtype=np.float64)
    km_per_row = np.pi * R_M / NROW / 1000.0
    sr = max(sigma_km / km_per_row, 0.5)
    for r0 in range(0, NROW, 128):
        r1 = min(r0 + 128, NROW)
        latc = np.abs(LAT[(r0 + r1) // 2])
        km_per_col = 2 * np.pi * R_M * np.cos(np.radians(min(latc, 88.0))) / NCOL / 1000.0
        sc = max(sigma_km / max(km_per_col, 1e-6), 0.5)
        pad = int(3 * sr)
        sl = slice(max(r0 - pad, 0), min(r1 + pad, NROW))
        blk = ndimage.gaussian_filter(F[sl], sigma=(sr, sc), mode=("nearest", "wrap"))
        out[r0:r1] = blk[r0 - sl.start: r0 - sl.start + (r1 - r0)]
    return out


def sph_dist_km(mask_from, mask_to):
    tr, tc = np.where(mask_to)
    la, lo = np.radians(LAT[tr]), np.radians(LON[tc])
    tree = cKDTree(np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], 1))
    sr, sc = np.where(mask_from)
    out = np.full((NROW, NCOL), np.inf)
    for i in range(0, len(sr), 1_000_000):
        rr, cc = sr[i:i+1_000_000], sc[i:i+1_000_000]
        la2, lo2 = np.radians(LAT[rr]), np.radians(LON[cc])
        P = np.stack([np.cos(la2) * np.cos(lo2), np.cos(la2) * np.sin(lo2), np.sin(la2)], 1)
        d, _ = tree.query(P, k=1, workers=-1)
        out[rr, cc] = 2 * np.arcsin(np.clip(d / 2, 0, 1)) * R_M / 1000.0
    return out

Q = np.zeros((NROW, NCOL))
total_sink_W = 0.0
print("\n--- sinks: drift heat distributed from each mouth ---")
print("   %-15s %10s %10s %10s %10s %10s" % ("sea", "PW", "h m", "v m/s", "decay km", "peak/mean"))
for (w, e, m0, m1, nm) in SECT:
    sea = ocean & (LAT[:, None] >= RING_LAT) & (LAT[:, None] <= POLAR_RING) & lonband(w, e)[None, :]
    if sea.sum() == 0 or nm not in by_sea:
        continue
    s = by_sea[nm]
    heat_W = s["flux_drift"] * s["area_M_sq_mi"] * 2.59e6 * 1e6
    mouth = ocean & (np.abs(LAT[:, None] - RING_LAT) < 1.0) & lonband(m0, m1)[None, :]
    if mouth.sum() == 0:
        mouth = sea & (np.abs(LAT[:, None] - RING_LAT) < 2.0)
    # SINK SHAPE FROM THE SOLVE (v20). Everything from here to the normalisation replaces the
    # exponential-in-distance kernel; the decay-length derivation below is kept only because
    # the printed diagnostic still reports it for comparison with v17/v19.
    # THE WARM-LAYER THICKNESS OF A SEA IS NOT THE MEDIAN OF ITS UNOUTCROPPED REMNANT.
    # v17 took median(h where h > 0) over the sea. These seas are 96-100% OUTCROPPED, so that
    # median was computed over 15,068 of 703,954 cells -- 2.1% of the basin, and the 2.1%
    # least representative of it -- and returned 244.6 m. The thickness that matters here is
    # the INFLOW layer the overflow maintains: bounded above by the sill crest, and from
    # residence time h = Q * tau / A. At 11.5 Sv over 5.9 M sq mi with tau = 3 yr that is
    # 71-76 m, which independently lands within 3% of the 75 m mixed layer used for heat
    # everywhere else in the chain. The v17 value made every decay length 3.4x too long, so
    # the mouth heat was spread far further around each basin than the physics supports.
    Q_sv = float(s["Q_total_sv"])                    # overflow transport, Sv
    area_sea = float(s["area_M_sq_mi"]) * 2.59e6 * 1e6
    h_sea = min(Q_sv * 1e6 * TAU_RES_YR * 3.156e7 / max(area_sea, 1.0), SILL_M)
    v_sea = float(np.mean(np.abs(v_surf[sea]))) if sea.any() else 0.02
    decay_km = RHO_W * CP_W * h_sea * max(v_sea, 5e-3) / B_EFF / 1000.0
    decay_km = float(np.clip(decay_km, 500.0, 20000.0))
    conv = np.where(sea, B_SEA * SEAT, 0.0)        # W/m2, straight from the solved field
    heat_W = float((conv * AREA).sum())             # what the circulation can deliver
    Q += conv
    total_sink_W += heat_W
    mean_flux = heat_W / float((sea * AREA).sum())
    print("   %-15s %10.3f %10.0f %10.3f %10.0f %9.2fx"
          % (nm, heat_W / 1e15, h_sea, v_sea, decay_km,
             conv[sea].max() / max(mean_flux, 1e-9)))

# ---- source: spread where water is actually flowing poleward ------------------------------
# The raw poleward-flow field is far too spiky to use as a weight: western boundary currents
# are narrow and fast, so a handful of cells were taking 539 W/m2 of deficit. Smooth it, and
# blend with a uniform floor so the deficit spreads over the basin the water actually drains
# rather than piling onto the jet that carries it.
src_region = ocean & (LAT[:, None] >= 0.0) & (LAT[:, None] < RING_LAT)
pole_flow = np.where(src_region, np.maximum(v_surf, 0.0), 0.0)
pole_flow = smooth_sphere(pole_flow, 800.0)
if (pole_flow * AREA).sum() <= 0:
    pole_flow = src_region.astype(float)
FLOOR = 0.4                                        # 40% uniform, 60% follows the flow
pf = pole_flow / max(pole_flow[src_region].mean(), 1e-30)
blend = np.where(src_region, FLOOR + (1 - FLOOR) * pf, 0.0)
src_w = blend / (blend * AREA).sum()
Q -= src_w * total_sink_W

# ---- smooth the whole field ------------------------------------------------------------------
# The sink was cut off at the sea walls, leaving a 35 W/m2 cliff there. Physically the ridge
# crest is 600 m down -- surface water does not stop at it -- and a cliff in a heating field
# is exactly what prints rectangular artifacts into L6/L7. Smooth on a spherical kernel, then
# restore the zero-sum constraint that smoothing perturbs.
Q = np.where(ocean, smooth_sphere(Q, 350.0), 0.0)
Q -= (Q * AREA).sum() / (ocean * AREA).sum() * ocean

# ---- verify the constraint -----------------------------------------------------------------
net = float((Q * AREA).sum())
print("\n--- zero-sum check ---")
print("   total sink  %+.4f PW" % (total_sink_W / 1e15))
print("   total source %+.4f PW" % (-total_sink_W / 1e15))
print("   NET         %+.3e W  (%.2e PW)  -- must be ~0" % (net, net / 1e15))
assert abs(net) < 1e-6 * total_sink_W, "Q_ocean does not integrate to zero"

src = Q < 0
print("\n--- the compensating cooling, where it actually lands ---")
print("   source region %.1f M sq mi, mean %.2f W/m2, peak %.1f W/m2"
      % ((src * AREA).sum() / 2.59e6 / 1e6, -Q[src].mean(), -Q[src].min()))

# ---- edge check: did this actually remove the discontinuities? -----------------------------
# Measure jumps only across OCEAN-TO-OCEAN neighbours. Q is an ocean field and is zero over
# land by definition, so a coastline shows a step that is not an artifact -- the first version
# of this check counted those and reported a spurious 25 W/m2.
print("\n--- sector-edge check (ocean-to-ocean neighbours only) ---")
oo_lon = ocean[:, :-1] & ocean[:, 1:]
oo_lat = ocean[:-1, :] & ocean[1:, :]
dlon = np.abs(np.diff(Q, axis=1))[oo_lon]
dlat = np.abs(np.diff(Q, axis=0))[oo_lat]
jump_new = float(max(dlon.max(), dlat.max()))
print("   largest ocean-to-ocean jump in Q: %.3f W/m2  (=%.3f C at B_eff 3.1)"
      % (jump_new, jump_new / 3.1))
print("   p99.9 of |dQ|: %.3f W/m2" % np.percentile(np.concatenate([dlon, dlat]), 99.9))
print("   v16 applied the warming basin-uniform: 9.58 C between adjacent cells")

zonal = (Q * AREA).sum(axis=1) / (AREA.sum(axis=1))
np.savez_compressed("q_ocean_v20.npz", Q=Q.astype(np.float32),
                    Q_zonal=zonal.astype(np.float32), lat=LAT.astype(np.float32),
                    _meta=np.array(["Zero-sum ocean heat-flux convergence. Sinks: drift heat decayed "
                                    "from each mouth with e-folding rho*cp*h*v/B_eff, derived "
                                    "per sea. Source: 0-56N ocean weighted by smoothed poleward "
                                    "flow. Integrates to zero to machine precision."]))
json.dump(dict(total_PW=round(total_sink_W / 1e15, 4), net_W=float(net),
               
               source_area_M_sq_mi=round(float((src * AREA).sum()) / 2.59e6 / 1e6, 1),
               source_mean_W_m2=round(float(-Q[src].mean()), 3),
               max_edge_jump_W_m2=round(jump_new, 3),
               zonal_min=round(float(zonal.min()), 3), zonal_max=round(float(zonal.max()), 3)),
          open("q_ocean_v20_report.json", "w"), indent=2)
print("\nwrote q_ocean_v20.npz, q_ocean_v20_report.json")
