"""L4 ocean — the v20 solver RE-POINTED at the new map (ADQ-36).

NOT RUN. The author directed: "re point the chain, do not run yet, but note
it in your audits." This file is the re-pointing; it refuses to execute
without an explicit --run flag.

WHAT THIS IS. A port of `modeling/cearoi_model/scripts/l4_ocean_v20_islands.py`
(2026-09-15, chain v20) onto the post-redraw world. The PHYSICS and the
CONSTANTS are carried over unchanged — barotropic Stommel, Godfrey island
rule, depth-dependent friction, direct sparse LU. Only the inputs and the
frame change. That is deliberate: the prior chain reached ACC 210 Sv and
gyres 102/68/137 Sv with R_CHAN = 0, and this session's from-scratch rebuild
did not, for reasons that were entirely about friction formulation and grid
(see CEAROI_PRIOR_WORK_SURVEY_2026-09-22.md).

CARRIED OVER UNCHANGED
    R_B = 4.3e-3, R_EDDY = 2.0e-7, R_CHAN = 0.0   friction
    K_FD = 0.13, N_FD = 6.0                       form-drag weight law
    H_MIN, H_MAX = 100, 12000 m                   depth clamp
    MIN_ISLAND_CELLS = 40                         island significance floor
    MR, MC = 656, 1312                            solve grid
    gauge: pin the south-polar cap (the landmass nothing circulates around)

WHAT CHANGED, AND WHY — the four adaptation decisions, declared

 1. LAND comes from `world_stitch_20260921_v1` instead of `g9_land_v11b`.
    The old geography carried 162.23 M sq mi of land and a 14.81 M sq mi
    Polnaria; the new one carries 155.13 and 4.33 (R44-5). This is the
    change that invalidates the prior chain's RESULTS while leaving its
    method sound.

 2. FRAME. The old solver assumed a full sphere (-90..+90). The new world
    frame truncates at +/-84.375 (R6-2). Rather than shrink the solver's
    frame - which would cut off the southern cap the ACC runs around - the
    481x1024 field is EMBEDDED in a full-sphere grid:
      * north of +84.375 -> OCEAN (R6-2: "poleward of +84.375 is ocean");
      * south of -84.375 -> LAND, because Polnaria's off-grid polar third is
        real land (3.31 M km^2, polnaria_world_20260919_v3).
    Getting this backwards would either open a fake polar passage or seal
    the ACC; it is stated here so it can be checked.

 3. BATHYMETRY comes from bed v5. H_m is the depth field, so the
    depth-dependent friction r = R_B/H_m now reads the new bed - shallow
    seas get more drag, as they should.

 4. WINDS. The old chain fed a 2-D curl/tx/ty from `l5_winds_v20.npz`. This
    session's L5 produces a ZONAL (1-D) profile, so it is broadcast to 2-D
    here. THAT IS A SIMPLIFICATION AND IT MATTERS: a zonally uniform wind
    cannot produce land-sea contrast in the stress field, so monsoon-driven
    and basin-asymmetric forcing is absent. Porting l5_winds_v20's 2-D
    construction is the better next step and is noted as debt, not hidden.

WHAT IS NOT PORTED YET. The rest of the chain - l4_thermocline_v20,
l4_advect_relax_v20, sst_overturning_v20, sea_temperature_v20, q_ocean_v20,
ebm_2d_v20 - is the heat budget proper. Each needs the same treatment. This
file is the first and the one everything else hangs off.
"""
import argparse
import hashlib
import json
import sys
import time
from datetime import date
from pathlib import Path

import numpy as np
import scipy.sparse as sp
from PIL import Image
from scipy import ndimage
from scipy.sparse.linalg import spsolve

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cearoi_metric_v1 as M

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
BED = RF / "bathymetry_20260921_v5/bathymetry_v5.npz"
WINDS = RF / "l5_winds_20260921_v1/l5_winds_v1.npz"
POLN = RF / "polnaria_world_20260919_v3/report.json"
GEN = RF / "l4_ocean_repointed_20260922_v1"

# ---- carried over from l4_ocean_v20_islands.py, unchanged ----
R_M = M.RADIUS_KM * 1000.0
OMEGA = 2 * np.pi / (28 * 3600)
RHO_W = 1027.0
R_B = 4.3e-3
R_EDDY = 2.0e-7
R_CHAN = 0.0
H_MIN, H_MAX = 100.0, 12000.0
K_FD, N_FD = 0.13, 6.0
MR, MC = 656, 1312
MIN_ISLAND_CELLS = 40
COS_SAFE = 5e-3
SV = 1.0e6


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def down(a, r=MR, c=MC, how=Image.BOX):
    return np.asarray(Image.fromarray(np.asarray(a, np.float32),
                                      mode="F").resize((c, r), how), np.float64)


def to_full_sphere(field, fill_north, fill_south):
    """Embed a +/-WORLD_LAT_MAX field in a -90..+90 frame (adaptation 2)."""
    h, w = field.shape
    span = 2 * M.WORLD_LAT_MAX
    rows_per_deg = h / span
    n_cap = int(round((90.0 - M.WORLD_LAT_MAX) * rows_per_deg))
    north = np.full((n_cap, w), fill_north, field.dtype)
    south = np.full((n_cap, w), fill_south, field.dtype)
    return np.vstack([north, field, south])


def main(run):
    if not run:
        print(__doc__.strip().split("\n\n")[0])
        print("\nRE-POINTED, NOT RUN (ADQ-36). Inputs resolved below; pass "
              "--run to execute.\n")
        for nm, p in (("bed v5", BED), ("L5 winds", WINDS),
                      ("polar handoff", POLN)):
            print(f"  {nm:16s} {'OK ' if p.exists() else 'MISSING '}{p.name}")
        print(f"\n  solve grid      {MR}x{MC}")
        print(f"  friction        r = R_B/H + R_EDDY + R_CHAN*w_fd  "
              f"(R_B={R_B}, R_EDDY={R_EDDY}, R_CHAN={R_CHAN})")
        print(f"  island floor    {MIN_ISLAND_CELLS} cells")
        print(f"  gauge           south-polar cap")
        print("\n  DECLARED SIMPLIFICATION: L5 wind is zonal (1-D) and is "
              "broadcast to 2-D;\n  land-sea stress contrast is therefore "
              "absent until l5_winds_v20's 2-D\n  construction is ported. "
              "Recorded as debt.")
        print("\n  Prior-chain benchmark on the OLD map: ACC 210 Sv, gyres "
              "102/68/137 Sv.\n  Those numbers are NOT expected to "
              "reproduce - Polnaria is now 4.33 M sq mi\n  against 14.81, so "
              "the southern boundary condition has changed (ADQ-36).")
        return

    if GEN.exists():
        raise SystemExit("REFUSED (S7-06 guard): generation exists")
    t0 = time.time()
    GEN.mkdir(parents=True)

    b = np.load(BED, allow_pickle=False)
    land_w, zbed_w = b["land"], b["z_bed"].astype(np.float64)
    # adaptation 2: north cap ocean (R6-2), south cap land (Polnaria off-grid)
    land_f = to_full_sphere(land_w.astype(np.float32), 0.0, 1.0)
    bath_f = to_full_sphere(zbed_w, -4000.0, 500.0)

    land = down(land_f) > 0.5
    H_m = np.clip(-down(bath_f), H_MIN, H_MAX)
    ocean = ~land

    w = np.load(WINDS, allow_pickle=False)
    lat_w, curl_1d = w["lat"], w["curl_annual"]
    LATm = np.linspace(90 - 90 / MR, -90 + 90 / MR, MR)
    curl = np.repeat(np.interp(LATm, lat_w[::-1], curl_1d[::-1])[:, None],
                     MC, 1)                       # adaptation 4
    taux = np.repeat(np.interp(LATm, lat_w[::-1], w["taux_annual"][::-1])[:, None],
                     MC, 1)

    phi = np.radians(LATm)
    cosp = np.cos(phi)
    DLAM = np.radians(360.0 / MC)
    DPHI = np.radians(180.0 / MR)
    beta = 2 * OMEGA * cosp / R_M
    usable = ocean & (np.abs(cosp) > COS_SAFE)[:, None]
    dy = R_M * DPHI

    lab, n = ndimage.label(land, structure=np.ones((3, 3)))
    for i in range(MR):
        a, bb = lab[i, 0], lab[i, -1]
        if a and bb and a != bb:
            lab[lab == bb] = a
    ids, counts = np.unique(lab[lab > 0], return_counts=True)
    big = ids[counts >= MIN_ISLAND_CELLS]
    cent = {k: LATm[np.where(lab == k)[0]].mean() for k in big}
    GAUGE = min(cent, key=lambda k: cent[k])
    islands = [k for k in big if k != GAUGE]
    isl_index = {k: i for i, k in enumerate(islands)}
    print(f"{len(ids)} land components, {len(big)} significant; gauge = "
          f"component {GAUGE} at lat {cent[GAUGE]:.1f}; {len(islands)} "
          f"island constants")

    land_frac = land.mean(axis=1)
    w_fd = 1.0 / (1.0 + (land_frac / K_FD) ** N_FD)
    r_field = R_B / H_m + R_EDDY + R_CHAN * w_fd[:, None]

    idx = -np.ones((MR, MC), np.int64)
    n_oc = int(usable.sum())
    idx[usable] = np.arange(n_oc)
    N = n_oc + len(islands)
    print(f"unknowns: {n_oc:,} ocean cells + {len(islands)} island constants")

    rows, cols, vals = [], [], []
    rhs = np.zeros(N)

    def add(r, c, v):
        rows.append(r); cols.append(c); vals.append(v)

    for i in range(MR):
        dx = R_M * cosp[i] * DLAM
        if abs(cosp[i]) <= COS_SAFE:
            continue
        for j in range(MC):
            if not usable[i, j]:
                continue
            k = idx[i, j]
            r_ij = r_field[i, j]
            diag = 0.0
            for (ii, jj, coef) in ((i, (j - 1) % MC, r_ij / dx ** 2),
                                   (i, (j + 1) % MC, r_ij / dx ** 2),
                                   (i - 1, j, r_ij / dy ** 2),
                                   (i + 1, j, r_ij / dy ** 2)):
                if ii < 0 or ii >= MR:
                    continue
                diag -= coef
                if usable[ii, jj]:
                    add(k, idx[ii, jj], coef)
                elif lab[ii, jj] in isl_index:
                    add(k, n_oc + isl_index[lab[ii, jj]], coef)
            add(k, k, diag)
            for (jj, coef) in (((j + 1) % MC, beta[i] / (2 * dx)),
                               ((j - 1) % MC, -beta[i] / (2 * dx))):
                if usable[i, jj]:
                    add(k, idx[i, jj], coef)
                elif lab[i, jj] in isl_index:
                    add(k, n_oc + isl_index[lab[i, jj]], coef)
            rhs[k] = curl[i, j] / RHO_W

    for kk in islands:
        req = n_oc + isl_index[kk]
        circ = 0.0
        ys, xs = np.where(lab == kk)
        for (i, j) in zip(ys, xs):
            dx = R_M * cosp[i] * DLAM
            for (ii, jj, dl, dn) in ((i, (j - 1) % MC, dy, dx),
                                     (i, (j + 1) % MC, dy, dx),
                                     (i - 1, j, dx, dy),
                                     (i + 1, j, dx, dy)):
                if ii < 0 or ii >= MR or not usable[ii, jj]:
                    continue
                add(req, idx[ii, jj], r_field[i, j] * dl / dn)
                add(req, req, -r_field[i, j] * dl / dn)
                if ii == i - 1:
                    circ += taux[i, j] / RHO_W * dx
                elif ii == i + 1:
                    circ -= taux[i, j] / RHO_W * dx
        rhs[req] = circ

    A = sp.csr_matrix(sp.coo_matrix((vals, (rows, cols)), shape=(N, N)))
    print(f"assembled in {time.time()-t0:.0f}s; solving ...", flush=True)
    v = spsolve(A.tocsc(), rhs)
    psi = np.zeros((MR, MC))
    psi[usable] = v[:n_oc]
    for kk in islands:
        psi[lab == kk] = v[n_oc + isl_index[kk]]

    south_psi = v[n_oc + isl_index[min(islands, key=lambda k: cent[k])]] \
        if islands else 0.0
    out = {"producer": "c1_l4_ocean_repointed_v1.py", "date": str(date.today()),
           "ported_from": "modeling/cearoi_model/scripts/l4_ocean_v20_islands.py",
           "grid": [MR, MC], "n_islands": len(islands),
           "constants": {"R_B": R_B, "R_EDDY": R_EDDY, "R_CHAN": R_CHAN,
                         "K_FD": K_FD, "N_FD": N_FD},
           "adaptations": ["land/bed from the new map", "full-sphere embed",
                           "bed v5 depths", "zonal wind broadcast (DEBT)"],
           "prior_chain_benchmark_OLD_map": {"ACC": 210, "gyres": [102, 68, 137]},
           "psi_range_Sv": [round(float(psi[usable].min() / SV), 1),
                            round(float(psi[usable].max() / SV), 1)],
           "provenance": {"bed": sha256(BED), "winds": sha256(WINDS)}}
    np.savez_compressed(GEN / "psi_annual.npz", psi=psi.astype(np.float32),
                        land=land, H_m=H_m.astype(np.float32), lat=LATm)
    (GEN / "report.json").write_text(json.dumps(out, indent=1,
                                                ensure_ascii=False),
                                     encoding="utf-8")
    print(f"psi {psi[usable].min()/SV:+.0f}..{psi[usable].max()/SV:+.0f} Sv "
          f"in {time.time()-t0:.0f}s -> {GEN.name}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", action="store_true",
                    help="actually solve (ADQ-36 held this back)")
    main(ap.parse_args().run)
