"""
diag_maris_v19.py -- why does Maris come out at -0.05 C when L/P gets +6.47?

Both sit on walled seas of almost the same area, fed by overflows of almost the same strength
(11.5 vs 11.5 Sv) at the same latitude band. If the geometry were symmetric the coasts would
be too. Candidate explanations, all testable from fields already on disk:

  A. MOUTH GEOMETRY -- how far the coast sits from the mouth along the actual flow, not as the
     crow flies. Heat decays along the path; a coast at the far end of the basin gets less.
  B. CIRCULATION -- whether the sea's own gyre carries mouth water toward the coast or past it.
  C. ICE -- a coast frozen for more of the year has a higher albedo and a colder EBM base, and
     its own winter freezing floor suppresses the density contrast driving its inflow.
  D. THE EBM BASE ITSELF -- before any ocean term, is Maris's latitude band simply colder?
"""
import json
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

R_M = 6530.0 * 1.60934 * 1000.0
NROW, NCOL = 2625, 5250
RING, POLAR = 56.0, 75.0
T_FREEZE = -1.9
land = np.load("g9_land_v11b.npy"); ocean = ~land
E = np.load("ebm_v19.npz"); T = E["T"].astype(np.float64); TW = E["T_winter"].astype(np.float64)
S = np.load("sst_overturning_v19.npz")
TH = np.load("l4_thermocline_v19.npz")
u, v = TH["u_surf"].astype(np.float64), TH["v_surf"].astype(np.float64)
LAT = np.linspace(90 - 90 / NROW, -90 + 90 / NROW, NROW)
LON = np.linspace(0, 360, NCOL, endpoint=False)
def lb(a, b): return ((LON >= a) & (LON <= b)) if b > a else ((LON >= a) | (LON <= b))
near_land = ndimage.binary_dilation(land, np.ones((3, 3)), iterations=6)

SEAS = {"Marisian Sea": (35.0, 115.0), "Torithic Sea": (180.0, 250.0), "Sironian Sea": (310.0, 30.0)}
COASTS = {"L/P north fjord coast": ((54.0, 59.3, 25.0, 78.0), "Sironian Sea"),
          "Maris": ((55.0, 69.6, 74.0, 116.5), "Marisian Sea"),
          "Sironia": ((53.0, 70.3, 330.0, 360.0), "Sironian Sea"),
          "Kal Torith": ((50.0, 72.4, 196.0, 227.4), "Torithic Sea")}
rep = json.load(open("sst_overturning_v19_report.json"))

def vecs(la, lo):
    p, l = np.radians(la), np.radians(lo)
    return np.stack([np.cos(p) * np.cos(l), np.cos(p) * np.sin(l), np.sin(p)], -1)

print("=" * 78); print("[A/B] MOUTH DISTANCE AND WHETHER THE FLOW POINTS AT THE COAST"); print("=" * 78)
print("%-24s %10s %10s %10s %10s" % ("coast", "km to mouth", "|u| cm/s", "toward mouth", "ocean dT"))
for nm, ((la0, la1, lo0, lo1), sea_nm) in COASTS.items():
    w, e = SEAS[sea_nm]
    mouth = ocean & (np.abs(LAT[:, None] - RING) < 1.0) & lb(w, e)[None, :]
    box = np.zeros((NROW, NCOL), bool)
    box[np.ix_((LAT >= la0) & (LAT <= la1), lb(lo0, lo1))] = True
    m = box & ocean & near_land
    mr, mc = np.where(mouth)
    tree = cKDTree(vecs(LAT[mr], LON[mc]))
    cr, cc = np.where(m)
    d, idx = tree.query(vecs(LAT[cr], LON[cc]), k=1)
    dist = 2 * R_M * np.arcsin(np.clip(d / 2, 0, 1)) / 1000.0
    # does the local flow have a component along the mouth->coast direction?
    dlon = np.radians(LON[cc] - LON[mc][idx]); dlat = np.radians(LAT[cr] - LAT[mr][idx])
    bx, by = dlon * np.cos(np.radians(LAT[cr])), dlat
    n = np.hypot(bx, by) + 1e-12
    align = (u[cr, cc] * bx / n + v[cr, cc] * by / n) / (np.hypot(u[cr, cc], v[cr, cc]) + 1e-9)
    print("%-24s %10.0f %10.2f %9.2f %10.2f"
          % (nm, dist.mean(), 100 * np.hypot(u[m], v[m]).mean(), align.mean(),
             rep["coasts"][nm]["ocean_dT"]))
print("   'toward mouth' is the cosine between the local current and the direction back to the")
print("   mouth: +1 means water arrives from the mouth, -1 means it is leaving toward it.")

print("\n" + "=" * 78); print("[C] ICE AND THE WINTER FLOOR"); print("=" * 78)
print("%-24s %10s %10s %10s" % ("coast", "winter C", "on floor %", "sea ice frac"))
for nm, ((la0, la1, lo0, lo1), sea_nm) in COASTS.items():
    box = np.zeros((NROW, NCOL), bool)
    box[np.ix_((LAT >= la0) & (LAT <= la1), lb(lo0, lo1))] = True
    m = box & ocean & near_land
    w, e = SEAS[sea_nm]
    sea = ocean & (LAT[:, None] >= RING) & (LAT[:, None] <= POLAR) & lb(w, e)[None, :]
    print("%-24s %10.2f %9.1f%% %10.2f"
          % (nm, TW[m].mean(), 100 * (TW[m] <= T_FREEZE + 0.05).mean(),
             float((TW[sea] <= T_FREEZE + 0.05).mean())))

print("\n" + "=" * 78); print("[D] THE EBM BASE, BEFORE ANY OCEAN TERM"); print("=" * 78)
print("%-24s %10s %10s %10s %10s" % ("coast", "mean lat", "EBM base", "advective", "final SST"))
for nm, ((la0, la1, lo0, lo1), sea_nm) in COASTS.items():
    box = np.zeros((NROW, NCOL), bool)
    box[np.ix_((LAT >= la0) & (LAT <= la1), lb(lo0, lo1))] = True
    m = box & ocean & near_land
    c = rep["coasts"][nm]
    print("%-24s %10.1f %10.2f %10.2f %10.2f"
          % (nm, LAT[np.where(m.any(1))[0]].mean(), c["ebm_base"], c["advective"], c["sst"]))
print("   the coast boxes are not at the same latitude -- that is the first thing to rule in or out.")
