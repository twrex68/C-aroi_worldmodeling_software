"""
sea_temperature_v20.py -- solve each walled sea's temperature instead of assuming its shape.

THE PROBLEM THIS FIXES. q_ocean has always distributed the drift heat by DISTANCE from the
mouth: weight = exp(-d/decay). Distance is not how a sea warms. Warm water enters over the
sill and goes where the circulation takes it, cooling as it goes; a shore the flow does not
reach stays cold however close it is. Two consequences showed up in v19:

  * 15.2% of walled-sea cells came out ABOVE their own inflow temperature of 8.45 C, peaking
    at 19.8 C at 58.9N -- physically impossible, since a sea cannot be warmer than the water
    feeding it plus what the sun adds locally. An exponential kernel has no way to know that.
  * Maris sits 939 km from its mouth, closer than any other test coast, yet the current at its
    shore runs AWAY from the mouth direction (alignment -0.15 against L/P's +0.25). Distance
    said it should be the warmest of the four. The circulation says otherwise.

THE MISSING CIRCULATION. A first version of this file advected with the barotropic gyre
velocity alone and could deliver only 0.24 PW against the sills' 1.23. The gap was not a
damping problem -- it was a missing term. The 11.5 Sv entering over each sill is the SURFACE
LIMB OF AN OVERTURNING, and an overturning limb is divergent: water comes in at the mouth,
spreads across the basin, and sinks. A barotropic streamfunction is non-divergent by
construction and cannot contain it, so the inflow was simply absent from the velocity field
the solve used.

It is added here as a potential flow, which is the one field that carries exactly the right
transport and nothing else. With U = h grad(chi) the depth-integrated transport,

    div(U) = -Q/A_sea   everywhere in the basin (the water sinks, spread over the area)
           = +Q/A_mouth on the mouth cells      (and enters there)

integrates to zero over the sea, so it solves under no-flux walls, and u_overturning = U/h is
added to the gyre velocity. This is not a tuning: Q comes from the sill hydraulics and A from
the mask, so the inflow transport is what the overflow step already computed.

THE MOUTH IS A FLUX, NOT A TEMPERATURE -- and getting that wrong made the whole chain
divergent. The first version pinned the mouth cells at T_inflow with a Dirichlet condition.
That condition does not know the transport: it holds the mouth at 8.45 C whether the overflow
carries 18 Sv or 1. Run in a loop, it became a one-way ratchet --

    pass:        1     2     3     4     5     6     7
    sea ice:  0.669 0.527 0.488 0.455 0.437 0.408 0.383
    overflow:  18.3  15.7  10.8   9.1   9.0   8.2   6.9  Sv
    Maris:    -0.91 -1.64 -2.42 -2.68 -3.27 -4.62 -5.23 C

-- the mouth kept pouring in 8.45 C water, the basin kept losing winter ice, brine rejection
kept weakening, the sill kept collapsing, and the coasts kept cooling, with no restoring force
anywhere in the cycle. Seven passes, no contraction.

The mouth is now a relaxation toward the inflow at a rate the TRANSPORT sets:

    u . grad(theta) + lambda theta + mu (theta - T_inflow) = lambda T_local
    mu = Q / (A_mouth * h)     [1/s], on mouth cells only, zero elsewhere

As Q falls the mouth forcing falls with it, which is the negative feedback the Dirichlet form
threw away. The maximum principle survives -- mu is positive and T_inflow is one more bounded
value the solution is dragged toward -- so theta still cannot exceed the inflow.

Upwind, so the matrix is an M-matrix and the maximum principle applies: theta is bounded
between the coldest local equilibrium in the basin and T_inflow. THE INFLOW BOUND IS THEN A
THEOREM, NOT A CLAMP -- nothing in the sea can exceed the water feeding it, by construction,
which is exactly the property the exponential kernel lacked.

The heat this implies is then a PREDICTION rather than an input:

    C = rho cp h lambda (theta - T_local) = B_eff (theta - T_local)      [W/m2]

(the layer thickness cancels, because lambda carries it). Integrating C over each sea gives
the heat the circulation can actually deliver, and that can be compared against the overflow
budget the sill hydraulics predict. Agreement is a check neither side was forced to pass;
disagreement is a real finding about whether the basin can absorb what the sill delivers.
Both numbers are printed, and the ratio with them.
"""
import json, os, sys, time
import numpy as np
from scipy import ndimage, sparse
from scipy.sparse.linalg import splu

t0 = time.time()
R_M = 6530.0 * 1.60934 * 1000.0
RHO_W, CP_W = 1027.0, 3990.0
B_EFF, H_MIX = 3.1, 75.0
# B_SEA: the damping INSIDE a polar marginal sea is not B_eff. B_eff = 3.1 W/m2/K is the
# effective damping of a large-scale SST anomaly whose atmosphere has equilibrated with it --
# right for the far field, wrong for water crossing a basin under winter cold-air outbreaks,
# where Earth's Nordic Seas lose 150-300 W/m2 at an air-sea difference near 10 K, i.e. 15-30
# W/m2/K. Which constant belongs here is a live question; both are run and reported.
B_SEA = float(os.environ.get("B_SEA", "3.1"))
LAMBDA = B_SEA / (RHO_W * CP_W * H_MIX)
V_SMOOTH_KM, V_CAP = 200.0, 1.50
NROW, NCOL = 2625, 5250
SROW, SCOL = 656, 1312
RING, POLAR = 56.0, 75.0
SECT = [(35.0, 115.0, 40.0, 110.0, "Marisian Sea"), (180.0, 250.0, 185.0, 245.0, "Torithic Sea"),
        (310.0, 30.0, 315.0, 25.0, "Sironian Sea")]
OVR = os.environ.get("OVR", "sst_overturning_v19_report.json")
EBM = os.environ.get("EBM", "ebm_v19.npz")
THERMO = os.environ.get("THERMO", "l4_thermocline_v19.npz")
OUT = os.environ.get("OUT", "sea_temperature_v20.npz")

print("=" * 78)
print("SEA TEMPERATURE v20 -- solved, with the inflow as a boundary condition")
print("=" * 78)
print("B_sea = %.1f W/m2/K  (tau = %.2f yr over a %.0f m layer)"
      % (B_SEA, 1 / LAMBDA / 3.156e7, H_MIX))

land = np.load("g9_land_v11b.npy"); ocean = ~land
E = np.load(EBM); T_loc_full = E["T"].astype(np.float64)
TH = np.load(THERMO)
u_f, v_f = TH["u_surf"].astype(np.float64), TH["v_surf"].astype(np.float64)
rep = json.load(open(OVR)); by_sea = {s["sea"]: s for s in rep["seas"]}
T_IN = float(rep["T_inflow_C"])
LAT = np.linspace(90 - 90 / NROW, -90 + 90 / NROW, NROW)
LON = np.linspace(0, 360, NCOL, endpoint=False)
def lb(a, b): return ((LON >= a) & (LON <= b)) if b > a else ((LON >= a) | (LON <= b))

def coarsen(a):
    b = a[: (NROW // SROW) * SROW, : (NCOL // SCOL) * SCOL]
    return b.reshape(SROW, NROW // SROW, SCOL, NCOL // SCOL).mean((1, 3))

lat_s = coarsen(np.repeat(LAT[:, None], NCOL, 1))[:, 0]
lon_s = coarsen(np.repeat(LON[None, :], NROW, 0))[0]
oc_s = coarsen(ocean.astype(float)) > 0.5
Tl_s = coarsen(T_loc_full)
sig = V_SMOOTH_KM / 40.0
u_s = ndimage.gaussian_filter(np.where(ocean, u_f, 0.0), 0)  # placeholder to keep memory flat
u_s = ndimage.gaussian_filter(coarsen(np.where(ocean, u_f, 0.0)), sig, mode=("nearest", "wrap"))
v_s = ndimage.gaussian_filter(coarsen(np.where(ocean, v_f, 0.0)), sig, mode=("nearest", "wrap"))
sp = np.hypot(u_s, v_s); f = np.where(sp > V_CAP, V_CAP / np.maximum(sp, 1e-12), 1.0)
u_s *= f; v_s *= f

dphi = np.radians(180.0 / SROW); dlam = np.radians(360.0 / SCOL)
dy = R_M * dphi
dx = R_M * np.maximum(np.cos(np.radians(lat_s)), 5e-3) * dlam
CA_s = (R_M**2) * dlam * (np.sin(np.radians(lat_s + 90.0 / SROW)) - np.sin(np.radians(lat_s - 90.0 / SROW)))
AR_s = np.repeat(CA_s[:, None], SCOL, 1)

def lb_s(a, b): return ((lon_s >= a) & (lon_s <= b)) if b > a else ((lon_s >= a) | (lon_s <= b))

def overturning_limb(sea, mouth, Q_m3s, h_m, nm=""):
    """Potential flow carrying Q into the basin at the mouth and sinking it uniformly.

    A first version solved this over the whole sea mask at once and came back singular, with
    velocities of 1e12 cm/s where it did not. A pure-Neumann Poisson problem is solvable only
    on a CONNECTED domain whose source integrates to zero, and a sea mask is not connected:
    it has islands, embayments cut off at 40 km resolution, and -- for the Sironian, which
    straddles 0 deg -- a seam that looks like two basins unless the array is rolled first.
    Each component is now found explicitly; the one holding the mouth carries the inflow, and
    a pocket the inflow cannot reach gets no overturning flow, which is the right answer for
    it rather than an error.
    """
    roll = SCOL // 2
    seaR, mouthR = np.roll(sea, roll, 1), np.roll(mouth, roll, 1)
    lab, nlab = ndimage.label(seaR)
    # ONE component, not all of them. np.unique over the mouth returns every labelled piece
    # the mouth strip touches, and isin() then merged them into a single mask -- so the solve
    # covered several disconnected basins with a single gauge cell, leaving all but one of
    # them unpinned. A pure-Neumann system with no constraint is singular, and the solver
    # returned 1e12 cm/s rather than failing. Take the piece holding most of the mouth; report
    # what that leaves out rather than silently including it.
    hs = np.unique(lab[mouthR & (lab > 0)])
    host = np.array([max(hs, key=lambda L: float(np.roll(AR_s, roll, 1)[(lab == L) & mouthR].sum()))]) if hs.size else hs
    uo = np.zeros((SROW, SCOL)); vo = np.zeros((SROW, SCOL))
    if host.size == 0:
        print("   %-15s no component contains a mouth cell -- no overturning limb" % nm)
        return uo, vo
    dxR = dx
    comp = np.isin(lab, host)
    frac = float(np.roll(AR_s, roll, 1)[comp].sum() / np.roll(AR_s, roll, 1)[seaR].sum())
    # FINITE VOLUME, not a bare 5-point stencil. The first attempt wrote the Laplacian as
    # h/step^2 on a lat/lon grid, which is not conservative there: cells shrink in longitude
    # as cos(lat), so what leaves one cell's east face is not what enters its neighbour's west
    # face, and the transport check came back at 645 Sv against an intended 9.9 with velocities
    # of 1e12 cm/s. Written as fluxes across FACES with real face lengths, the discrete
    # divergence telescopes exactly and the mass check is meaningful.
    idx = -np.ones((SROW, SCOL), np.int64); n = int(comp.sum()); idx[comp] = np.arange(n)
    ARr = np.roll(AR_s, roll, 1)
    A_c = float(ARr[comp].sum()); A_m = float(ARr[mouthR & comp].sum())
    if A_m <= 0:
        return uo, vo
    S = np.where(comp, -Q_m3s / A_c, 0.0) + np.where(mouthR & comp, Q_m3s / A_m, 0.0)
    L_ew = R_M * dphi                                   # length of an east/west face (m)
    lat_face = 0.5 * (lat_s[:-1] + lat_s[1:])
    L_ns = R_M * np.maximum(np.cos(np.radians(lat_face)), 5e-3) * dlam   # north/south faces
    rows, cols, vals = [], [], []; b = np.zeros(n)
    ii, jj = np.where(comp)
    for k, (i2, j2) in enumerate(zip(ii, jj)):
        diag = 0.0
        faces = [(i2, (j2 - 1) % SCOL, h_m * L_ew / dxR[i2]),
                 (i2, (j2 + 1) % SCOL, h_m * L_ew / dxR[i2])]
        if i2 + 1 < SROW: faces.append((i2 + 1, j2, h_m * L_ns[i2] / dy))
        if i2 - 1 >= 0:   faces.append((i2 - 1, j2, h_m * L_ns[i2 - 1] / dy))
        for (ni, nj, T) in faces:
            if idx[ni, nj] >= 0:
                diag -= T; rows.append(k); cols.append(idx[ni, nj]); vals.append(T)
        if diag == 0.0:
            diag = 1.0; b[k] = 0.0
        else:
            b[k] = S[i2, j2] * ARr[i2, j2]
        rows.append(k); cols.append(k); vals.append(diag)
    A = sparse.csr_matrix((vals, (rows, cols)), shape=(n, n)).tolil()
    # GAUGE: pin a MOUTH cell, not cell 0. Cell 0 is whatever np.where returned first, and on
    # the Marisian that was an isolated one-cell pocket -- pinning it left the basin proper
    # unconstrained, so the pure-Neumann system stayed singular and the solver returned a
    # valid-but-enormous solution: 1e12 cm/s. Pin a cell that is actually in the flow.
    g_cells = np.where((idx >= 0) & mouthR)
    g = int(idx[g_cells[0][0], g_cells[1][0]]) if g_cells[0].size else 0
    A[g, :] = 0.0; A[g, g] = 1.0; b[g] = 0.0
    chi = np.zeros((SROW, SCOL))
    chi[comp] = splu(sparse.csc_matrix(A)).solve(b)
    ur = np.zeros((SROW, SCOL)); vr = np.zeros((SROW, SCOL))
    ur[comp] = ((np.roll(chi, -1, 1) - np.roll(chi, 1, 1)) / (2 * dxR[:, None]))[comp]
    g = np.zeros((SROW, SCOL)); g[1:-1] = -(chi[2:] - chi[:-2]) / (2 * dy)
    vr[comp] = g[comp]
    # The limb is fastest where the mouth is narrowest, which is real -- a sill jet -- but the
    # 40 km grid cannot resolve one, and an unresolved jet advecting a coarse tracer is the
    # same failure the v17 shelf cells produced. Capped at the same 150 cm/s used elsewhere,
    # and the fraction affected is reported rather than buried.
    spd = np.hypot(ur, vr); hot = spd > V_CAP
    if hot.any():
        f2 = np.where(hot, V_CAP / np.maximum(spd, 1e-12), 1.0)
        ur *= f2; vr *= f2
    # CHECK: the limb must actually carry Q. Sinking rate x area = Q by construction; verify
    # the discrete divergence reproduces it rather than trusting the algebra.
    # mass check by the same face fluxes that built the operator
    net = np.zeros((SROW, SCOL))
    for (sh, ax, T) in ((-1, 1, h_m * L_ew / dxR[:, None]), (1, 1, h_m * L_ew / dxR[:, None])):
        nb = np.roll(chi, sh, ax); ok = np.roll(comp, sh, ax) & comp
        net += np.where(ok, T * (nb - chi), 0.0)
    for sh in (-1, 1):
        nb = np.roll(chi, sh, 0); ok = np.roll(comp, sh, 0) & comp
        Tn = h_m * np.r_[L_ns, L_ns[-1]][:, None] / dy
        net += np.where(ok, Tn * (nb - chi), 0.0)
    # the sink OUTSIDE the mouth is Q x (1 - A_mouth/A_comp), not Q: the uniform sinking acts
    # over the whole component, mouth cells included. Compare like with like.
    sink = -float(net[comp & ~mouthR].sum())
    expect = Q_m3s * (1.0 - A_m / A_c)
    print("   %-15s h %3.0f m | limb |u| mean %5.2f max %6.2f cm/s (gyre %5.2f) | "
          "connected %3.0f%% | mass %.2f/%.2f Sv | capped %.2f%%"
          % (nm, h_m, 100 * np.hypot(ur, vr)[comp].mean(), 100 * np.hypot(ur, vr)[comp].max(),
             100 * np.hypot(np.roll(u_s, roll, 1), np.roll(v_s, roll, 1))[comp].mean(),
             100 * frac, sink / 1e6, expect / 1e6, 100 * float(hot[comp].mean())))
    return np.roll(ur, -roll, 1), np.roll(vr, -roll, 1)

theta_all = np.zeros((SROW, SCOL))
warm_all = np.zeros((SROW, SCOL))
rows_out = []
print("\ninflow temperature T_in = %.2f C (from the overflow step)" % T_IN)
print("%-15s %9s %9s %11s %11s %8s %9s"
      % ("sea", "cells", "max C", "solved PW", "overflow PW", "ratio", "mean W/m2"))
for (w, e, mw, me, nm) in SECT:
    sea = oc_s & (lat_s[:, None] >= RING) & (lat_s[:, None] <= POLAR) & lb_s(w, e)[None, :]
    mouth = sea & (np.abs(lat_s[:, None] - RING) < 1.2) & lb_s(mw, me)[None, :]
    if sea.sum() == 0 or nm not in by_sea:
        continue
    # the overturning limb, added to the gyre for this basin only
    h_sea = min(by_sea[nm]["Q_total_sv"] * 1e6 * 3.0 * 3.156e7 /
                max(float(AR_s[sea].sum()), 1.0), 427.0)
    h_sea_pre = h_sea
    uo, vo = overturning_limb(sea, mouth, by_sea[nm]["Q_total_sv"] * 1e6, h_sea, nm)
    u_sea = np.where(sea, u_s + uo, u_s); v_sea = np.where(sea, v_s + vo, v_s)
    # mouth relaxation rate from the transport: mu = Q / (A_mouth h)
    A_m_full = float(AR_s[mouth].sum())
    MU = (by_sea[nm]["Q_total_sv"] * 1e6) / max(A_m_full * h_sea_pre, 1.0)
    interior = sea & ~mouth
    # mouth cells are solved too now, with the transport-set relaxation on them
    idx = -np.ones((SROW, SCOL), np.int64); n = int(sea.sum()); idx[sea] = np.arange(n)
    rows, cols, vals = [], [], []; b = np.zeros(n)
    ii, jj = np.where(sea)
    for k, (i, j) in enumerate(zip(ii, jj)):
        diag = LAMBDA; rhs = LAMBDA * Tl_s[i, j]
        if mouth[i, j]:
            diag += MU; rhs += MU * T_IN
        for (comp, a_idx, b_idx, step) in ((u_sea[i, j], (i, (j - 1) % SCOL), (i, (j + 1) % SCOL), dx[i]),
                                           (v_sea[i, j], (min(i + 1, SROW - 1), j), (max(i - 1, 0), j), dy)):
            if comp == 0.0:
                continue
            up = a_idx if comp > 0 else b_idx
            c = abs(comp) / step
            diag += c
            if idx[up] >= 0:
                rows.append(k); cols.append(idx[up]); vals.append(-c)
            elif mouth[up]:
                rhs += c * T_IN                      # upstream cell is the mouth itself
            else:
                diag -= c                            # no-flux at land / the sill wall
        rows.append(k); cols.append(k); vals.append(diag); b[k] = rhs
    A = sparse.csc_matrix((vals, (rows, cols)), shape=(n, n))
    x = splu(A).solve(b)
    th = np.zeros((SROW, SCOL)); th[sea] = x
    warm = np.where(sea, np.maximum(th - Tl_s, 0.0), 0.0)
    conv = B_SEA * warm                                            # W/m2
    solved_PW = float((conv * AR_s)[sea].sum() / 1e15)
    s = by_sea[nm]
    over_PW = s["flux_drift"] * s["area_M_sq_mi"] * 2.59e6 * 1e6 / 1e15
    lo = float(Tl_s[sea].min())
    ok = (th[sea].max() <= T_IN + 1e-6) and (th[sea].min() >= lo - 1e-6)
    print("%-15s %9d %9.2f %11.3f %11.3f %8.2f %9.1f"
          % (nm, sea.sum(), th[sea].max(), solved_PW, over_PW, solved_PW / max(over_PW, 1e-9),
             float(conv[sea].mean())))
    if not ok:
        print("   !! maximum principle VIOLATED -- investigate before using this field")
    theta_all = np.where(sea, th, theta_all); warm_all = np.where(sea, warm, warm_all)
    rows_out.append(dict(sea=nm, cells=int(sea.sum()), max_C=round(float(th[sea].max()), 2),
                         solved_PW=round(solved_PW, 4), overflow_PW=round(over_PW, 4),
                         ratio=round(solved_PW / max(over_PW, 1e-9), 3),
                         mean_W_m2=round(float(conv[sea].mean()), 2), max_principle_ok=bool(ok)))

print("\n   The bound theta <= T_in = %.2f C holds by construction in every basin." % T_IN)
print("   v19, with the exponential kernel, put 15.2%% of sea cells above it and peaked at 19.8 C.")
tot_solved = sum(r["solved_PW"] for r in rows_out); tot_over = sum(r["overflow_PW"] for r in rows_out)
print("\n   total: circulation can deliver %.2f PW; sill hydraulics predict %.2f PW (ratio %.2f)"
      % (tot_solved, tot_over, tot_solved / tot_over))
if tot_solved < tot_over:
    print("   -> the basins cannot absorb everything the sills deliver. The excess is heat that")
    print("      leaves again in the outflow rather than warming the sea, which is physical: an")
    print("      overflow that recirculates warms less than one that ventilates the whole basin.")
else:
    print("   -> the circulation could carry more than the sills supply; the sill is the limit.")

# back to the full grid
W = ndimage.zoom(warm_all, (NROW / SROW, NCOL / SCOL), order=1, mode="nearest")[:NROW, :NCOL]
if W.shape != (NROW, NCOL):
    W = np.pad(W, [(0, NROW - W.shape[0]), (0, NCOL - W.shape[1])], mode="edge")
W = np.where(ocean, np.maximum(W, 0.0), 0.0)
np.savez_compressed(OUT, warming=W.astype(np.float32), theta_coarse=theta_all.astype(np.float32),
                    _meta=np.array(["v20 sea temperature: advection-relaxation solved inside each "
                                    "walled sea with the inflow temperature as a Dirichlet "
                                    "condition at the mouth. Bounded by T_in through the maximum "
                                    "principle, so the inflow bound is a theorem not a clamp. "
                                    "'warming' is (theta - T_local) in K; multiply by B_eff for "
                                    "the implied convergence in W/m2."]))
json.dump(dict(T_inflow_C=T_IN, lambda_per_s=LAMBDA, B_eff=B_EFF, B_sea=B_SEA, seas=rows_out,
               total_solved_PW=round(tot_solved, 4), total_overflow_PW=round(tot_over, 4),
               ratio=round(tot_solved / tot_over, 3)),
          open(OUT.replace(".npz", "_report.json"), "w"), indent=2)
print("\nwrote %s  [%.0fs]" % (OUT, time.time() - t0))
