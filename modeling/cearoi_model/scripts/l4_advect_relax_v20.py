"""
l4_advect_relax_v20.py -- the advective SST anomaly, solved instead of guessed.

WHAT WAS WRONG (diag_advection_v17.py / diag_velocity_v17.py)

v13-v17 computed the advective anomaly as a LOCAL BALANCE,

    T' = -(u . grad T_env) / LAMBDA,   LAMBDA = 1/(90 days)

which says the anomaly at a point is whatever the local gradient and the local velocity
imply, with no memory of where the water came from. Four things were wrong with it:

  1. LAMBDA over a 75 m mixed layer is an effective damping of 39.5 W/m2/K. The overturning
     anomaly in the same model is damped at B_eff = 3.1. Same kind of quantity, 12.7x apart.
  2. It was never budget-checked: the implied convergence was 18.8 PW gross against a 2.77 PW
     ocean ceiling, and -277 W/m2 at Maris against the overturning's +31.
  3. A local balance is unbounded. The largest raw value in the v17 field was 2648 C, and
     17-19% of the cells at Maris and Kal Torith sat on the +-15 C clamp -- so the clamp, not
     the physics, was setting those two coasts.
  4. The velocity it used is transport/column-depth, which on a shelf cell turns a gyre-scale
     transport into a 2 m/s jet. The two cold coasts were the two whose boxes sample shelf.

WHAT THIS DOES INSTEAD

Solve the steady advection-relaxation equation for the TEMPERATURE, upwind, on the 40 km
solve grid, with no-flux at coasts:

    u . grad theta + lambda theta = lambda T_env,   lambda = B_eff / (rho cp H_mix)
    T' = theta - T_env

A FIRST ATTEMPT SOLVED FOR T' DIRECTLY and ran to -1690 C. The equation was right; the
discretisation was not. Advection of T' was upwind but the source -u.grad T_env was centred,
and two different operators for the same derivative do not cancel, so the source manufactured
extrema the advection could not carry away. Solving for theta puts BOTH derivatives in the
same upwind operator. The matrix is then an M-matrix with positive off-diagonals, which has a
maximum principle: theta is bounded between the min and max of T_env everywhere, always. Water
arriving at a coast cannot be colder than the coldest water it passed through. No clamp, and
no way for the term to run away in a future rerun. This is the same equation, but it
carries the anomaly DOWNSTREAM and lets it decay, instead of re-deriving it at every point
from scratch. Three consequences, all of them the point:

  * It is BOUNDED BY CONSTRUCTION. An anomaly is built from the environmental temperatures the
    water actually passed through, so water arriving at a coast can never be colder than where
    it came from. Nothing can reach 2648 C, and no clamp is needed.
  * It has the RIGHT DAMPING. lambda is derived from B_eff, so the advective and overturning
    anomalies are damped by the same constant -- the inconsistency is gone rather than hidden.
  * It represents PERSISTENCE, which the local balance could not. Warm water carried poleward
    stays warm for a decay length downstream. That mechanism is what makes a Norway, and the
    old form had no way to express it.

VELOCITY TREATMENT, stated rather than implied. Two corrections, both with precedent in this
model (q_ocean_v17 smoothed its source weighting over 800 km for exactly this reason):
  * smoothed over 200 km, because what is being advected is a large-scale SST anomaly and a
    sub-resolution boundary jet should not carry it;
  * capped at 150 cm/s, Earth's western-boundary-current core speed. 0.44% of ocean cells
    exceed 100 cm/s in the raw field; this touches only those.

NORTHERN WARM-LAYER THICKNESS (diag_outcrop_v17.py) -- and where it does NOT belong. The
three seas are 96-100% outcropped, so the model uses the full 4,700 m column there. That is
correct for the VELOCITY: a barotropic flow's surface velocity is its transport over the whole
column, which is why the sea interiors are slow and only the shelf cells are fast. It would be
wrong for the HEAT depth, which is what sets the relaxation rate. The heat depth is the inflow
layer: bounded above by the 427 m sill crest, and from residence time h = Q tau / A at 11.5 Sv
over 5.9 M sq mi with tau = 3 yr, it is 71-76 m. That lands within 3% of the 75 m mixed layer
already in use -- so the outcrop investigation CONFIRMS the depth the model was using for heat
rather than changing it. The 4,700 m column never touched the heat budget; it only ever
inflated shelf velocities, which the smoothing and cap below address directly.


VERSION NOTE (v20): physics unchanged from v19; re-run on the v20 chain, whose sink field
is solved in sea_temperature_v20.py with the inflow as a boundary condition and the
overturning limb added to the velocity field. B_sea = 15 W/m2/K, the value at which sill
hydraulics and basin absorption agree (1.23 vs 1.27 PW).
"""
import json, time
import numpy as np
from scipy import ndimage, sparse
from scipy.sparse.linalg import splu

t0 = time.time()
R_M = 6530.0 * 1.60934 * 1000.0
RHO_W, CP_W = 1027.0, 3990.0
B_EFF, H_MIX = 3.1, 75.0
LAMBDA = B_EFF / (RHO_W * CP_W * H_MIX)        # DERIVED, not chosen
V_SMOOTH_KM, V_CAP = 200.0, 1.50
NROW, NCOL = 2625, 5250
SROW, SCOL = 656, 1312                          # 40 km solve grid
RING_LAT, POLAR_RING = 56.0, 75.0
SILL_M, TAU_RES_YR = 427.0, 3.0

print("=" * 78)
print("v18 ADVECTIVE ANOMALY -- solved, bounded, damped at B_eff")
print("=" * 78)
print("lambda = B_eff/(rho cp H_mix) = %.3e /s  (tau = %.2f yr, was 90 d = %.1f W/m2/K)"
      % (LAMBDA, 1.0 / LAMBDA / 3.156e7, RHO_W * CP_W * H_MIX / (3 * 30 * 86400.0)))

land = np.load("g9_land_v11b.npy"); ocean = ~land
depth = np.load("g9_bathy_v15.npy").astype(np.float64)
E = np.load("ebm_v20.npz"); T_env = E["T"].astype(np.float64)
TH = np.load("l4_thermocline_v20.npz")
psi_u, psi_v = TH["u_surf"].astype(np.float64), TH["v_surf"].astype(np.float64)
h_eff = TH["h_eff"].astype(np.float64)
outc = TH["outcrop"]
LAT = np.linspace(90 - 90 / NROW, -90 + 90 / NROW, NROW)
LON = np.linspace(0, 360, NCOL, endpoint=False)
def lonband(a, b): return ((LON >= a) & (LON <= b)) if b > a else ((LON >= a) | (LON <= b))
SECT = [(35.0, 115.0, "Marisian Sea"), (180.0, 250.0, "Torithic Sea"), (310.0, 30.0, "Sironian Sea")]

# ---- northern warm-layer thickness, derived -------------------------------------------------
rep17 = json.load(open("sst_overturning_v19_report.json"))
h_north = {}
for s in rep17["seas"]:
    Q = s["Q_total_sv"] * 1e6; A = s["area_M_sq_mi"] * 2.59e6 * 1e6
    h_north[s["sea"]] = min(Q * TAU_RES_YR * 3.156e7 / A, SILL_M)
H_NORTH = float(np.mean(list(h_north.values())))
print("northern warm-layer thickness from residence time (tau=%.0f yr), sill-capped at %.0f m:"
      % (TAU_RES_YR, SILL_M))
for k, v in h_north.items():
    print("   %-15s %6.0f m" % (k, v))
print("   used: %.0f m  (was the full water column, median 4,700 m)" % H_NORTH)

# rebuild the advecting velocity: transport = u * h_eff as the model had it, then re-divide
# by the physically supported column
north = np.zeros_like(ocean)
for (w, e, nm) in SECT:
    north |= ocean & (LAT[:, None] >= RING_LAT) & (LAT[:, None] <= POLAR_RING) & lonband(w, e)[None, :]
# velocity is left as transport/column (correct for barotropic flow); H_NORTH is a heat
# depth and is checked against H_MIX rather than used to rescale u.
print("   vs the %.0f m mixed layer already used for heat: %+.0f%% -- the outcrop finding"
      % (H_MIX, 100 * (H_NORTH - H_MIX) / H_MIX))
print("   CONFIRMS the heat depth rather than changing it. The 4,700 m column is used only")
print("   for velocity, where it is right, and the shelf cells it inflates are handled below.")
u_a, v_a = psi_u.copy(), psi_v.copy()

def coarsen(a, how="mean"):
    b = a[: (NROW // SROW) * SROW, : (NCOL // SCOL) * SCOL]
    b = b.reshape(SROW, NROW // SROW, SCOL, NCOL // SCOL)
    return b.mean((1, 3)) if how == "mean" else b.max((1, 3))

oc_s = coarsen(ocean.astype(np.float64)) > 0.5
u_s_, v_s_ = coarsen(u_a), coarsen(v_a)
Te_s = coarsen(T_env)
lat_s = coarsen(np.repeat(LAT[:, None], NCOL, 1))[:, 0]

# smooth + cap
sig = V_SMOOTH_KM / (40.0)
u_s_ = ndimage.gaussian_filter(np.where(oc_s, u_s_, 0.0), sig, mode=("nearest", "wrap"))
v_s_ = ndimage.gaussian_filter(np.where(oc_s, v_s_, 0.0), sig, mode=("nearest", "wrap"))
sp = np.hypot(u_s_, v_s_); fac = np.where(sp > V_CAP, V_CAP / np.maximum(sp, 1e-12), 1.0)
u_s_ *= fac; v_s_ *= fac
print("\nadvecting velocity after %.0f km smoothing and a %.0f cm/s cap:" % (V_SMOOTH_KM, 100 * V_CAP))
print("   |u| cm/s p50 %.2f  p90 %.2f  p99 %.2f  max %.1f  (cells at the cap: %.3f%%)"
      % (*np.percentile(np.hypot(u_s_, v_s_)[oc_s] * 100, [50, 90, 99]),
         np.hypot(u_s_, v_s_)[oc_s].max() * 100, 100 * (fac[oc_s] < 1).mean()))

# ---- build the upwind operator ----------------------------------------------------------------
idx = -np.ones((SROW, SCOL), np.int64); n = int(oc_s.sum()); idx[oc_s] = np.arange(n)
dphi = np.radians(180.0 / SROW); dlam = np.radians(360.0 / SCOL)
dy = R_M * dphi
dx = R_M * np.maximum(np.cos(np.radians(lat_s)), 5e-3) * dlam

rhs_f = LAMBDA * Te_s          # solving for theta:  u.grad theta + lambda theta = lambda T_env

rows, cols, vals = [], [], []
b = np.zeros(n)
J, I = np.meshgrid(np.arange(SCOL), np.arange(SROW))
for i in range(SROW):
    for j in range(SCOL):
        k = idx[i, j]
        if k < 0: continue
        diag = LAMBDA
        u, v = u_s_[i, j], v_s_[i, j]
        # zonal upwind (periodic in longitude)
        jw, je = (j - 1) % SCOL, (j + 1) % SCOL
        if u > 0:
            ku = idx[i, jw]
            c = u / dx[i]
            diag += c
            if ku >= 0: rows.append(k); cols.append(ku); vals.append(-c)
            else: diag -= c                      # no-flux: upstream = self
        elif u < 0:
            ku = idx[i, je]
            c = -u / dx[i]
            diag += c
            if ku >= 0: rows.append(k); cols.append(ku); vals.append(-c)
            else: diag -= c
        # meridional upwind: v > 0 is northward, row index decreases northward
        if v > 0:
            ku = idx[i + 1, j] if i + 1 < SROW else -1
            c = v / dy
            diag += c
            if ku >= 0: rows.append(k); cols.append(ku); vals.append(-c)
            else: diag -= c
        elif v < 0:
            ku = idx[i - 1, j] if i - 1 >= 0 else -1
            c = -v / dy
            diag += c
            if ku >= 0: rows.append(k); cols.append(ku); vals.append(-c)
            else: diag -= c
        rows.append(k); cols.append(k); vals.append(diag)
        b[k] = rhs_f[i, j]

A = sparse.csc_matrix((vals, (rows, cols)), shape=(n, n))
print("\nsolving %d unknowns, %d nonzeros ..." % (n, A.nnz))
x = splu(A).solve(b)
res = float(np.abs(A @ x - b).max())
th_s = np.zeros((SROW, SCOL)); th_s[oc_s] = x
Tp_s = np.where(oc_s, th_s - Te_s, 0.0)
print("   residual %.2e" % res)
lo, hi = float(Te_s[oc_s].min()), float(Te_s[oc_s].max())
print("   theta range %+.2f .. %+.2f C   inside T_env range %+.2f .. %+.2f  -> %s"
      % (x.min(), x.max(), lo, hi,
         "maximum principle holds" if x.min() >= lo - 1e-6 and x.max() <= hi + 1e-6 else "VIOLATED"))
print("   T' range %+.2f .. %+.2f C   (the v17 local balance ran to 2648 C before clamping)"
      % (Tp_s[oc_s].min(), Tp_s[oc_s].max()))

# ---- budget ------------------------------------------------------------------------------------
# ZERO-SUM: an advective redistribution cannot warm or cool the ocean on net. The raw solve
# comes out with a small net because the velocity field is not exactly non-divergent (p99 of
# |div U| L / |U| is 0.35) and because no-flux at the coast is an approximation. The offset is
# removed as an area-weighted mean, the same correction q_ocean_v17 applies to its own field,
# and its size is REPORTED rather than absorbed silently.
CA_s = (R_M**2) * dlam * (np.sin(np.radians(lat_s + 90.0 / SROW)) - np.sin(np.radians(lat_s - 90.0 / SROW)))
AR_s = np.repeat(CA_s[:, None], SCOL, 1)
conv0 = np.where(oc_s, B_EFF * Tp_s, 0.0)
net0 = float((conv0 * AR_s).sum() / 1e15)
offset = float((Tp_s * AR_s)[oc_s].sum() / AR_s[oc_s].sum())
Tp_s = np.where(oc_s, Tp_s - offset, 0.0)
conv = np.where(oc_s, B_EFF * Tp_s, 0.0)                            # = B_eff * T', W/m2
net = float((conv * AR_s).sum() / 1e15); gross = float((np.abs(conv) * AR_s).sum() / 1e15)
print("\n--- zero-sum correction ---")
print("   raw solve net %+.4f PW -> removed as a uniform %+.3f C (%.2f W/m2) offset; net now %+.2e PW"
      % (net0, -offset, -offset * B_EFF, net))
Fp = -np.cumsum((conv * AR_s).sum(1)) / 1e15
i56 = int(np.argmin(np.abs(lat_s - 56)))
print("\n--- budget (the v17 term was never held to this) ---")
print("   implied convergence  net %+.2e PW   gross |.| %.2f PW   (v17: +0.80 / 18.79)"
      % (net, gross))
print("   |W/m2| p50 %.1f  p90 %.1f  p99 %.1f  max %.0f   (v17: 2.5 / 22.9 / 237 / 104677)"
      % (*np.percentile(np.abs(conv[oc_s]), [50, 90, 99]), np.abs(conv[oc_s]).max()))
print("   implied poleward transport at 56N %.2f PW against the 2.77 PW ceiling" % Fp[i56])

# ---- back to the full grid and the coasts ---------------------------------------------------------
Tp = ndimage.zoom(Tp_s, (NROW / SROW, NCOL / SCOL), order=1, mode="nearest")[:NROW, :NCOL]
if Tp.shape != (NROW, NCOL):
    pad = [(0, NROW - Tp.shape[0]), (0, NCOL - Tp.shape[1])]
    Tp = np.pad(Tp, pad, mode="edge")
Tp = np.where(ocean, ndimage.gaussian_filter(Tp, 2.0, mode=("nearest", "wrap")), 0.0)
near_land = ndimage.binary_dilation(land, np.ones((3, 3)), iterations=6)
COASTS = [("L/P north fjord coast", 54.0, 59.3, 25.0, 78.0), ("Maris", 55.0, 69.6, 74.0, 116.5),
          ("Sironia", 53.0, 70.3, 330.0, 360.0), ("Kal Torith", 50.0, 72.4, 196.0, 227.4)]
print("\n--- advective anomaly at the four coasts ---")
print("%-24s %10s %10s %9s" % ("coast", "v18 (C)", "v19 (C)", "change"))
out = {}
for nm, la0, la1, lo0, lo1 in COASTS:
    box = np.zeros((NROW, NCOL), bool)
    box[np.ix_((LAT >= la0) & (LAT <= la1), lonband(lo0, lo1))] = True
    m = box & ocean & near_land
    a = float(np.mean(Tp[m])); old = rep17["coasts"][nm]["advective"]
    out[nm] = dict(v18=old, v19=round(a, 2), change=round(a - old, 2))
    print("%-24s %10.2f %10.2f %+9.2f" % (nm, old, a, a - old))

np.savez_compressed("l4_advect_relax_v20.npz", dT_advective=Tp.astype(np.float32),
                    u_adv=u_a.astype(np.float32), v_adv=v_a.astype(np.float32),
                    _meta=np.array(["v19 advective SST anomaly: steady advection-relaxation "
                                    "u.gradT' + lambda T' = -u.gradT_env solved upwind on the "
                                    "40 km grid. lambda derived from B_eff=3.1 so it matches "
                                    "the overturning term. Bounded by source-water temperature; "
                                    "no clamp. Velocity smoothed 200 km, capped 150 cm/s, and "
                                    "northern outcropped cells use a %.0f m inflow layer rather "
                                    "than the full column." % H_NORTH]))
json.dump(dict(lambda_per_s=LAMBDA, tau_yr=round(1 / LAMBDA / 3.156e7, 2), B_eff=B_EFF,
               H_north_m=round(H_NORTH, 1), h_north_per_sea={k: round(v, 1) for k, v in h_north.items()},
               v_smooth_km=V_SMOOTH_KM, v_cap_m_s=V_CAP, residual=res,
               net_PW_raw=round(net0, 4), zero_sum_offset_C=round(-offset, 3), net_PW=net, gross_PW=round(gross, 2), F_56N_PW=round(float(Fp[i56]), 3),
               Tprime_min=round(float(x.min()), 2), Tprime_max=round(float(x.max()), 2),
               coasts=out), open("l4_advect_relax_v20_report.json", "w"), indent=2)
print("\nwrote l4_advect_relax_v20.npz  [%.0fs]" % (time.time() - t0))
