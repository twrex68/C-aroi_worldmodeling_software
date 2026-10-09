"""
l4_ocean_v13b_islands.py -- re-solve L4 with the ISLAND RULE applied.

THE BUG THIS FIXES. l4_ocean_v13.py imposed psi = 0 on every landmass. Its own header
flagged this as a known limitation. In a global ocean with no lateral walls, EVERY
landmass is an island: none of them has any a-priori reason to sit on the psi = 0
contour. Forcing them all onto it forbids any net circulation AROUND a landmass, which
means no throughflow can pass between two of them.

That is not a cosmetic error on this world. Three of the four coasts under test --
Maris, Sironia, Kal Torith -- are northern shields of 2.0-2.6 M sq mi standing in open
ocean. Warm water reaching them has to flow BETWEEN landmasses. With psi pinned to zero
on all of them, that flow is prohibited by construction, and the SST step duly returned
+0.2, -1.4, -0.2, -3.0 C against canon's +10 to +15.

THE RULE (Godfrey 1989). Each island carries its own constant of integration psi_k, an
unknown solved for rather than assumed. The extra equation per island is the vanishing of
the net torque on it: integrated around the island contour, the frictional stress the
ocean exerts must balance the wind stress applied along the same contour,

        \\oint r (d psi / d n) dl  =  (1/rho) \\oint tau . dl

One landmass must still be pinned to fix the overall gauge (psi is defined up to a
constant). Polnaria is the natural choice: it is the south-polar cap, the one landmass
whose contour is not a path any circulation routes around.

WHAT THIS DOES NOT FIX. The solve is still barotropic Stommel, still annual-mean, and
the thermocline is still diagnosed afterwards rather than solved with the flow. If the
coasts remain cold with the island rule applied, the shortfall is structural and the
next honest move is an overturning (thermohaline) component, not more tuning -- the Sill
is described in canon as feeding an overturning, and a wind-driven barotropic model
cannot produce one.


VERSION NOTE (v19): identical physics to v17; re-run on the v19 chain. The inputs changed,
not the method -- the 2-D temperature field is now derived in ebm_2d_v20.py from this
version's own solves instead of inheriting v16's longitudinal pattern, and q_ocean_v19
derives its decay length from the inflow layer rather than the unoutcropped remnant.


VERSION NOTE (v20): physics unchanged from v19; re-run on the v20 chain, whose sink field
is solved in sea_temperature_v20.py with the inflow as a boundary condition and the
overturning limb added to the velocity field. B_sea = 15 W/m2/K, the value at which sill
hydraulics and basin absorption agree (1.23 vs 1.27 PW).
"""
import json, sys, time
import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import spsolve, lgmres, spilu, LinearOperator
from scipy import ndimage
from PIL import Image

sys.path.insert(0, "/tmp/claude-0/-home-claude/cf538d4c-b292-51e8-abc5-489e3d3bc618/scratchpad")

t0 = time.time()
R_M    = 6530.0 * 1.60934 * 1000.0
OMEGA  = 2 * np.pi / (28 * 3600)
RHO_W  = 1027.0
R_B    = 4.3e-3
R_EDDY = 2.0e-7
H_MIN, H_MAX = 100.0, 12000.0
K_FD, N_FD = 0.13, 6.0
MR, MC = 656, 1312
MIN_ISLAND_CELLS = 40          # below this an island cannot steer basin-scale flow
COS_SAFE = 5e-3

def down(a, r=MR, c=MC, how=Image.BOX):
    return np.asarray(Image.fromarray(np.asarray(a, np.float32), mode="F").resize((c, r), how), np.float64)

print("=" * 78)
print("L4 v13b -- ISLAND RULE APPLIED")
print("=" * 78)

land_f = np.load("g9_land_v11b.npy")
bath_f = np.load("g9_bathy_v15.npy")
W = np.load("l5_winds_v20.npz")
land = down(land_f.astype(np.float32)) > 0.5
H_m  = np.clip(-down(bath_f), H_MIN, H_MAX)
curl = down(W["curl"])
tx, ty = down(W["tx"]), down(W["ty"])
ocean = ~land

LATm = np.linspace(90 - 90 / MR, -90 + 90 / MR, MR)
phi  = np.radians(LATm); cosp = np.cos(phi)
DLAM = np.radians(360.0 / MC); DPHI = np.radians(180.0 / MR)
beta = 2 * OMEGA * cosp / R_M
usable = ocean & (np.abs(cosp) > COS_SAFE)[:, None]
dy = R_M * DPHI

# ---- identify islands (periodic in longitude) ------------------------------------------
lab, n = ndimage.label(land, structure=np.ones((3, 3)))
# stitch components that wrap the date line
for i in range(MR):
    a, b = lab[i, 0], lab[i, -1]
    if a and b and a != b:
        lab[lab == b] = a
ids, counts = np.unique(lab[lab > 0], return_counts=True)
big = ids[counts >= MIN_ISLAND_CELLS]
print("\n%d land components at solve resolution, %d with >= %d cells"
      % (len(ids), len(big), MIN_ISLAND_CELLS))

# gauge: pin the south-polar cap (the landmass nothing circulates around)
cent_lat = {k: LATm[np.where(lab == k)[0]].mean() for k in big}
GAUGE = min(cent_lat, key=lambda k: cent_lat[k])
islands = [k for k in big if k != GAUGE]
print("   gauge (psi=0): component %d, centroid latitude %.1f  (the south-polar cap)"
      % (GAUGE, cent_lat[GAUGE]))
print("   %d islands carry their own constant of integration" % len(islands))
for k in sorted(islands, key=lambda k: -counts[list(ids).index(k)])[:8]:
    rs, cs = np.where(lab == k)
    print("      id %-4d %6d cells  lat %.1f..%.1f" % (k, len(rs), LATm[rs].max(), LATm[rs].min()))

# every land cell not in an island of its own falls back to the gauge value
isl_index = {k: i for i, k in enumerate(islands)}

def psi_land_ref(i, j):
    """Return ('const', 0.0) for gauge/small land, or ('island', idx) for a real island."""
    k = lab[i, j]
    if k in isl_index:
        return ("island", isl_index[k])
    return ("const", 0.0)

# ---- assemble --------------------------------------------------------------------------
land_frac = land.mean(axis=1)
w_fd = 1.0 / (1.0 + (land_frac / K_FD) ** N_FD)
R_CHAN = 0.0
r_field = R_B / H_m + R_EDDY + R_CHAN * w_fd[:, None]

idx = -np.ones((MR, MC), np.int64)
n_oc = int(usable.sum())
idx[usable] = np.arange(n_oc)
N = n_oc + len(islands)
print("\nunknowns: %d ocean cells + %d island constants = %d" % (n_oc, len(islands), N))

rows, cols, vals = [], [], []
rhs = np.zeros(N)

for i in range(MR):
    if not usable[i].any():
        continue
    dxm = R_M * DLAM * max(cosp[i], COS_SAFE)
    for jj in np.where(usable[i])[0]:
        k = idx[i, jj]
        rc = r_field[i, jj]
        diag = 0.0
        for di, dj, dd in ((0, 1, dxm), (0, -1, dxm), (1, 0, dy), (-1, 0, dy)):
            i2, j2 = i + di, (jj + dj) % MC
            c = rc / dd ** 2
            diag -= c
            if 0 <= i2 < MR:
                if usable[i2, j2]:
                    rows.append(k); cols.append(idx[i2, j2]); vals.append(c)
                elif land[i2, j2]:
                    kind, w = psi_land_ref(i2, j2)
                    if kind == "island":
                        rows.append(k); cols.append(n_oc + w); vals.append(c)
        rows.append(k); cols.append(k); vals.append(diag)
        jp, jm = (jj + 1) % MC, (jj - 1) % MC
        b = beta[i] / (2 * dxm)
        for jn, s in ((jp, b), (jm, -b)):
            if usable[i, jn]:
                rows.append(k); cols.append(idx[i, jn]); vals.append(s)
            elif land[i, jn]:
                kind, w = psi_land_ref(i, jn)
                if kind == "island":
                    rows.append(k); cols.append(n_oc + w); vals.append(s)
        rhs[k] = curl[i, jj] / RHO_W

# ---- one island-rule equation per island ------------------------------------------------
# frictional torque around the contour = wind torque along the same contour
print("building island-rule constraints  [%.0fs]" % (time.time() - t0))
bnd = ndimage.binary_dilation(land, np.ones((3, 3))) & ocean
for k in islands:
    eq = n_oc + isl_index[k]
    ring = bnd & ndimage.binary_dilation(lab == k, np.ones((3, 3)))
    rr, cc = np.where(ring)
    wind = 0.0
    for i, j in zip(rr, cc):
        if not usable[i, j]:
            continue
        dxm = R_M * DLAM * max(cosp[i], COS_SAFE)
        # which neighbours are this island? the normal points from ocean into land
        for di, dj, dl, dn in ((0, 1, dy, dxm), (0, -1, dy, dxm),
                               (1, 0, dxm, dy), (-1, 0, dxm, dy)):
            i2, j2 = i + di, (j + dj) % MC
            if not (0 <= i2 < MR) or lab[i2, j2] != k:
                continue
            c = r_field[i, j] * dl / dn
            rows.append(eq); cols.append(idx[i, j]); vals.append(c)
            rows.append(eq); cols.append(n_oc + isl_index[k]); vals.append(-c)
            # wind stress tangential to the contour along this edge
            wind += (tx[i, j] * (-dj) * dl + ty[i, j] * (-di) * dl) / RHO_W
    rhs[eq] = wind

A = sp.csr_matrix(sp.coo_matrix((vals, (rows, cols)), shape=(N, N)))
print("matrix %dx%d, %d nonzeros  [%.0fs]" % (N, N, A.nnz, time.time() - t0))

try:
    x = spsolve(A.tocsc(), rhs)
    how = "direct sparse LU"
except Exception:
    ilu = spilu(A.tocsc(), drop_tol=1e-5, fill_factor=12)
    x, info = lgmres(A, rhs, M=LinearOperator((N, N), ilu.solve), rtol=1e-10, maxiter=800)
    how = "ILU-preconditioned LGMRES (info=%d)" % info
resid = np.linalg.norm(A @ x - rhs) / max(np.linalg.norm(rhs), 1e-30)
print("solved (%s), relative residual %.2e  [%.0fs]" % (how, resid, time.time() - t0))

psi = np.zeros((MR, MC))
psi[usable] = x[:n_oc]
for k in islands:                     # paint the island constants onto their land cells
    psi[lab == k] = x[n_oc + isl_index[k]]

isl_sv = np.array([x[n_oc + isl_index[k]] for k in islands]) / 1e6
print("\nisland constants: %.0f .. %.0f Sv, median |psi_k| %.1f Sv"
      % (isl_sv.min(), isl_sv.max(), np.median(np.abs(isl_sv))))
print("   (all were forced to 0 in v13a -- any nonzero value is circulation that run forbade)")

# ---- diagnostics -------------------------------------------------------------------------
def acc_sv(p):
    band = (LATm < -35) & (LATm > -72)
    return float(np.abs(p[band]).max() / 1e6)

def gyre(la0, la1, lo0, lo1):
    r0, r1 = np.searchsorted(-LATm, -la1), np.searchsorted(-LATm, -la0)
    c0, c1 = int(lo0 / 360 * MC), int(lo1 / 360 * MC)
    sub = psi[r0:r1, c0:c1]
    return float((sub.max() - sub.min()) / 1e6) if sub.size else float("nan")

table = [("Austral circumpolar", acc_sv(psi), 232, 224),
         ("N subtropical gyre", gyre(12, 40, 90, 170), 120, 100),
         ("S subtropical gyre", gyre(-40, -12, 90, 170), 75, 74),
         ("N subpolar gyre", gyre(48, 70, 0, 120), 190, 119)]
print("\n=== transports (Sv) === %-24s %8s %8s %8s" % ("", "v13b", "canon", "v13a"))
for nm, v, c, a in table:
    print("   %-28s %8.0f %8d %8d" % (nm, v, c, a))
print("   psi range %.0f .. %.0f Sv" % (psi.min() / 1e6, psi.max() / 1e6))

psi_full = np.asarray(Image.fromarray(psi.astype(np.float32), mode="F")
                      .resize((5250, 2625), Image.BILINEAR), np.float32)
np.savez_compressed("l4_ocean_v20.npz", psi=psi.astype(np.float32), psi_full=psi_full,
                    H=H_m.astype(np.float32), land=land,
                    island_psi=isl_sv.astype(np.float32),
                    _meta=np.array(["L4 v13b: Stommel barotropic WITH the island rule. Each "
                                    "landmass above %d cells carries its own constant of "
                                    "integration, solved via the Godfrey torque balance; the "
                                    "south-polar cap is the gauge. v13a forced psi=0 on all "
                                    "land, forbidding circulation between landmasses."
                                    % MIN_ISLAND_CELLS]))
json.dump(dict(n_islands=len(islands), residual=float(resid), solver=how,
               island_psi_min_sv=round(float(isl_sv.min()), 1),
               island_psi_max_sv=round(float(isl_sv.max()), 1),
               transports={nm: round(v) for nm, v, _, _ in table},
               transports_v13a={nm: a for nm, _, _, a in table}),
          open("l4_ocean_v20_report.json", "w"), indent=2)
print("\nwrote l4_ocean_v20.npz  [%.0fs]" % (time.time() - t0))
