"""
l4_ocean_v13.py -- L4 barotropic ocean circulation on the v13 world.

Stommel vorticity balance:   r grad^2 psi + beta d(psi)/dx = curl(tau) / rho
solved on a 656x1312 grid (~40 km), the resolution the v12 run used, then upsampled.

Forcing: l5_winds_v13.npz (new F5.6V star, v11b mask).
Floor:   g9_bathy_v13.npy  (new shelf/slope/rise, the Sill west of Maris, the four warm-water
         steering complexes, and the Austral island arc).

THE THREE v12 DIVERGENCES ARE RE-DERIVED FRESH (author ruling 2026-09-14), not inherited:

  1. The circumpolar brake. v12 concluded R_CHAN = 0 sufficed on v3fix9 geography and that
     canon's calibrated 1.47e-6 was unnecessary -- but v13's Austral passage is a different
     shape. Rather than assume either value, the brake is computed from the actual land
     fraction of each latitude circle with the smooth form-drag weight law
         w = 1 / (1 + (land_fraction / k)^n),   k = 0.13, n = 6
     A step-function cutoff is the failure mode to avoid: it switches the brake off entirely
     the moment a circle's land fraction drops below the cutoff, which can leave a
     nearly-blocked circle with almost no drag and a runaway current through the last gap.
  2. SH subtropical transport -- reported as it comes out, against canon's 75 Sv.
  3. Palantine / Sill anomalies -- belong to the 1.5-layer thermal step, not this solve.

KNOWN LIMITATION, stated rather than hidden. This applies psi = 0 on every land boundary. The
island rule says each separate landmass needs its own constant of integration, and that matters
most exactly where Cearoi has an island arc sitting inside the circumpolar current. The
momentum-budget cross-check below is therefore run independently, because a linear barotropic
solver cannot generate topographic form drag from a barrier's shape on its own -- that needs
standing meanders. The brake has to be imposed through the drag term, so the barrier's physical
capacity to supply it is verified separately.
"""
import json, sys, time
import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import spsolve, lgmres, spilu, LinearOperator
from scipy import ndimage
from PIL import Image
sys.path.insert(0, "/tmp/claude-0/-home-claude/cf538d4c-b292-51e8-abc5-489e3d3bc618/scratchpad")
from helpers_v11 import *

t0 = time.time()
R_M    = 6530.0 * 1.60934 * 1000.0
OMEGA  = 2 * np.pi / (28 * 3600)
RHO_W  = 1027.0
R_B    = 4.3e-3          # bottom-drag coefficient, m/s   (v12)
R_EDDY = 2.0e-7          # Munk lateral eddy dissipation  (v12)
H_MIN, H_MAX = 100.0, 12000.0
K_FD, N_FD = 0.13, 6.0   # form-drag weight law
MR, MC = 656, 1312

def down(a, r=MR, c=MC, how=Image.BOX):
    return np.asarray(Image.fromarray(np.asarray(a, np.float32), mode="F").resize((c, r), how), np.float64)

land_f = np.load("g9_land_v11b.npy")
bath_f = np.load("g9_bathy_v13.npy")
W = np.load("l5_winds_v13.npz")
land = down(land_f.astype(np.float32)) > 0.5
H_m  = np.clip(-down(bath_f), H_MIN, H_MAX)
curl = down(W["curl"])
ocean = ~land
print("grid %dx%d, ocean fraction %.3f, median depth %.0f m  [%.0fs]"
      % (MR, MC, ocean.mean(), np.median(H_m[ocean]), time.time()-t0))

LATm = np.linspace(90 - 90/MR, -90 + 90/MR, MR)
phi = np.radians(LATm); cosp = np.cos(phi)
DLAM = np.radians(360.0/MC); DPHI = np.radians(180.0/MR)
beta = 2*OMEGA*cosp/R_M
COS_SAFE = 5e-3
usable = ocean & (np.abs(cosp) > COS_SAFE)[:, None]

# ---- the circumpolar brake, re-derived from the actual geometry ---------------------------
land_frac = land.mean(axis=1)
w_fd = 1.0/(1.0 + (land_frac/K_FD)**N_FD)          # 1 where open, ->0 where well blocked
# scale target: Earth's ACC (137 Sv) x the channel's width ratio to Drake Passage.
# Cearoi's Austral pinch is ~1,047 mi against Drake's ~497 mi -> ratio 2.11 -> ~289 Sv target.
DRAKE_MI, CEAROI_PINCH_MI, ACC_EARTH = 497.0, 1047.0, 137.0
ACC_TARGET = ACC_EARTH * CEAROI_PINCH_MI/DRAKE_MI
print("\ncircumpolar brake (re-derived, not inherited)")
op = np.where((LATm < -35) & (LATm > -70) & (w_fd > 0.5))[0]
print("   open SH rows (w_fd>0.5): %d, land fraction %.4f..%.4f"
      % (len(op), land_frac[op].min() if len(op) else 0, land_frac[op].max() if len(op) else 0))
print("   scale target = %.0f Sv (Earth ACC %.0f x pinch ratio %.2f)" % (ACC_TARGET, ACC_EARTH, CEAROI_PINCH_MI/DRAKE_MI))

R_CHAN = 0.0     # re-derived below if the free run overshoots the scale target
def build_and_solve(r_chan):
    r_field = R_B/H_m + R_EDDY + r_chan*w_fd[:, None]
    idx = -np.ones((MR, MC), np.int64); n = int(usable.sum())
    idx[usable] = np.arange(n)
    rows, cols, vals = [], [], []
    rhs = np.zeros(n)
    dy = R_M*DPHI
    for i in range(MR):
        if not usable[i].any(): continue
        dxm = R_M*DLAM*max(cosp[i], COS_SAFE)
        for jj in np.where(usable[i])[0]:
            k = idx[i, jj]
            rc = r_field[i, jj]
            diag = 0.0
            for di, dj, dd in ((0, 1, dxm), (0, -1, dxm), (1, 0, dy), (-1, 0, dy)):
                i2, j2 = i+di, (jj+dj) % MC
                c = rc/dd**2
                diag -= c
                if 0 <= i2 < MR and usable[i2, j2]:
                    rows.append(k); cols.append(idx[i2, j2]); vals.append(c)
            rows.append(k); cols.append(k); vals.append(diag)
            # beta d(psi)/dx, centred
            jp, jm = (jj+1) % MC, (jj-1) % MC
            b = beta[i]/(2*dxm)
            if usable[i, jp]: rows.append(k); cols.append(idx[i, jp]); vals.append(b)
            if usable[i, jm]: rows.append(k); cols.append(idx[i, jm]); vals.append(-b)
            rhs[k] = curl[i, jj]/RHO_W
    A = sp.csr_matrix(sp.coo_matrix((vals, (rows, cols)), shape=(n, n)))
    try:
        psi_v = spsolve(A.tocsc(), rhs)
        how = "direct sparse LU"
    except Exception:
        ilu = spilu(A.tocsc(), drop_tol=1e-5, fill_factor=12)
        Mop = LinearOperator((n, n), ilu.solve)
        psi_v, info = lgmres(A, rhs, M=Mop, rtol=1e-10, maxiter=600)
        how = "ILU-preconditioned LGMRES (info=%d)" % info
    psi = np.zeros((MR, MC)); psi[usable] = psi_v
    resid = np.linalg.norm(A@psi_v - rhs)/max(np.linalg.norm(rhs), 1e-30)
    return psi, how, resid

psi, how, resid = build_and_solve(R_CHAN)
print("\nsolved (%s), relative residual %.2e  [%.0fs]" % (how, resid, time.time()-t0))

def acc_sv(psi):
    band = (LATm < -35) & (LATm > -72)
    return float(np.abs(psi[band]).max()/1e6)

acc0 = acc_sv(psi)
print("   free run (R_CHAN=0): ACC max|psi| = %.0f Sv   scale target %.0f Sv" % (acc0, ACC_TARGET))
if acc0 > 1.25*ACC_TARGET:
    lo, hi = 0.0, 1e-5
    for _ in range(14):
        mid = 0.5*(lo+hi)
        p2, _, _ = build_and_solve(mid)
        if acc_sv(p2) > ACC_TARGET: lo = mid
        else: hi = mid
    R_CHAN = 0.5*(lo+hi)
    psi, how, resid = build_and_solve(R_CHAN)
    print("   braked: R_CHAN = %.3e -> ACC %.0f Sv" % (R_CHAN, acc_sv(psi)))
else:
    print("   no brake needed: the island-arc geometry holds it within 25%% of target (R_CHAN = 0)")

# ---- momentum-budget cross-check ------------------------------------------------------------
band = (LATm < -35) & (LATm > -72)
tx = down(W["tx"])
dy = R_M*DPHI
area_band = float((2*np.pi*R_M*cosp[band]*dy).sum())
wind_mom = float((tx[band]*(2*np.pi*R_M*cosp[band, None]/MC)).sum()*dy)
H_bar = float(np.median(H_m[band[:, None] & ocean]))
dSSH = 0.25
g_acc = 1.215*9.81
arc_rows = np.where(band & (land_frac > 0.02))[0]
arc_h = float(np.median(H_m[arc_rows][ocean[arc_rows]])) if len(arc_rows) else H_bar
form_drag = RHO_W*g_acc*dSSH*arc_h*float(land_frac[band].sum()*2*np.pi*R_M/MR)
print("\nmomentum-budget cross-check (the solver cannot make form drag from shape alone)")
print("   wind momentum input over the open band : %.3e N" % abs(wind_mom))
print("   form drag the arc can supply @ %.2f m SSH drop: %.3e N" % (dSSH, form_drag))
print("   ratio %.1fx -- %s" % (form_drag/max(abs(wind_mom), 1e-30),
      "arc is comfortably capable, its exact shape is not load-bearing"
      if form_drag > 3*abs(wind_mom) else "CLOSE CALL: arc continuity becomes a design constraint"))

# ---- diagnostics -------------------------------------------------------------------------------
def gyre(la0, la1, lo0, lo1):
    r0, r1 = np.searchsorted(-LATm, -la1), np.searchsorted(-LATm, -la0)
    c0, c1 = int(lo0/360*MC), int(lo1/360*MC)
    sub = psi[r0:r1, c0:c1]
    return float((sub.max()-sub.min())/1e6) if sub.size else float("nan")

print("\n=== transports (Sv) ===  %-28s %10s %10s" % ("", "v13", "canon"))
rows = [("Austral circumpolar", acc_sv(psi), 232),
        ("N subtropical gyre", gyre(12, 40, 90, 170), 120),
        ("S subtropical gyre", gyre(-40, -12, 90, 170), 75),
        ("N subpolar gyre", gyre(48, 70, 0, 120), 190)]
for nm, v, c in rows:
    print("   %-28s %10.0f %10d" % (nm, v, c))
print("   psi range %.0f .. %.0f Sv" % (psi.min()/1e6, psi.max()/1e6))

psi_full = np.asarray(Image.fromarray(psi.astype(np.float32), mode="F").resize((NCOL, NROW), Image.BILINEAR), np.float32)
np.savez_compressed("l4_ocean_v13.npz", psi=psi.astype(np.float32), psi_full=psi_full,
                    H=H_m.astype(np.float32), land=land, w_fd=w_fd.astype(np.float32),
                    _meta=np.array(["L4 v13 Stommel barotropic on g9_bathy_v13 + l5_winds_v13. "
                                    "R_CHAN re-derived from geometry via the smooth form-drag law "
                                    "(k=0.13,n=6), NOT inherited from v12. psi=0 on all land "
                                    "(island rule not applied -- see header)."]))
json.dump(dict(R_CHAN=float(R_CHAN), acc_sv=round(acc_sv(psi)), acc_target=round(ACC_TARGET),
               residual=float(resid), solver=how,
               transports={nm: round(v) for nm, v, _ in rows},
               momentum_ratio=round(form_drag/max(abs(wind_mom), 1e-30), 1)),
          open("l4_ocean_v13_report.json", "w"), indent=2)
print("\nwrote l4_ocean_v13.npz, l4_ocean_v13_report.json  [%.0fs]" % (time.time()-t0))
