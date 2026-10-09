"""L4 ocean — the v20 solver RE-POINTED at the new map, v2 (ADQ-36).

NOT RUN. The author directed: "re point the chain, do not run yet, but note
it in your audits." This file is the re-pointing; it refuses to execute
without an explicit --run flag.

v2 REPAIRS three defects the Codex S9 audit found in v1 and this integrator
reproduced at source before adopting them:

  * F01-ORIENT (v3, R57) - the island-rule TANGENT expression swapped the two
    stress components, making the wind term identically zero for a purely
    zonal wind. Proven in test_island_rule_v1.py and repaired here. The legacy
    `l4_ocean_v20_islands.py` carries the same expression and is deliberately
    LEFT UNTOUCHED as a frozen historical artifact (R57-2): its transports
    (ACC 210 Sv, gyres 102/68/137) are NO LONGER A BENCHMARK.

  * F01 - the island-rule loop iterated over LAND cells and evaluated the
    drag coefficient there. Land depth clamps to H_MIN = 100 m, so
    r = R_B/H was ~34x too large on every island boundary (reproduced:
    29,382 shoreline faces, median land/wet ratio 33.88, max 55.25; the
    audit measured 32.37 / 55.25). The v20 original walks the WET ring and
    evaluates r there. v2 restores that, and with it the original's
    tangential contour wind term using BOTH stress components rather than
    a north/south taux rule.
  * F02 - the Minith face contract was written into the bed report and then
    never read by the solver. v2 loads it and records it in the output, so
    a consumer cannot silently treat a raster opening as the authored
    hydraulic section. NOTE: loading is not yet APPLYING - the operator
    does not implement a contracted face, so the contract is carried and
    reported, and the gap is stated rather than papered over.
  * F08 - the output key was `psi` on a new grid while `l4_thermocline_v20`
    expects `psi_full` and defaults to `l4_ocean_v13.npz`. v2 writes BOTH
    keys plus an explicit schema block (producer, version, grid, units,
    source hashes) so a downstream default cannot silently pick up an old
    file.

Still open and NOT fixed here: F05 (the operator has no f/H topographic
steering, so it cannot test the ridge's isobath mechanism), F09 (the wind
is prescribed and zonal), F10 (bed v5 predates the R47 trench candidate).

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
GEN = RF / "l4_ocean_repointed_20260922_v2"
FACE = RF / "bathymetry_20260921_v5/report.json"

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
        print("\n  v2 REPAIRS (Codex S9 audit, each reproduced at source):")
        print("    F01  island drag now evaluated on the WET ring "
              "(was ~34x too large on land)")
        print("    F02  Minith face contract LOADED and reported "
              "(operator still does not apply it)")
        print("    F08  writes psi AND psi_full + an explicit schema")
        print("\n  STILL OPEN, stated not hidden:")
        print("    F05  no f/H topographic steering - cannot test the "
              "ridge's isobath mechanism")
        print("    F09  wind is prescribed and zonal (no 2-D structure, "
              "no seasonal reversal)")
        print("    F10  bed v5 predates the R47 trench candidate")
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

    # F02: load the authored passage contracts. Loading is not applying -
    # the operator has no contracted-face implementation yet; carrying them
    # here stops a consumer treating the raster opening as the contract.
    face_contracts = json.loads(FACE.read_text(encoding="utf-8")).get(
        "face_contracts", [])
    print(f"face contracts loaded: {[f['id'] for f in face_contracts]} "
          f"(carried, NOT yet applied by the operator - F02)")

    w = np.load(WINDS, allow_pickle=False)
    lat_w, curl_1d = w["lat"], w["curl_annual"]
    LATm = np.linspace(90 - 90 / MR, -90 + 90 / MR, MR)
    curl = np.repeat(np.interp(LATm, lat_w[::-1], curl_1d[::-1])[:, None],
                     MC, 1)                       # adaptation 4
    taux = np.repeat(np.interp(LATm, lat_w[::-1], w["taux_annual"][::-1])[:, None],
                     MC, 1)
    # the L5 field is zonal, so the meridional stress is identically zero.
    # Carried explicitly so the contour integral is the v20 expression and
    # a future 2-D wind drops straight in (F09 debt).
    tauy = np.zeros_like(taux)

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

    # F01 REPAIR: walk the WET ring around each island and evaluate the drag
    # coefficient on the wet cell, as l4_ocean_v20_islands.py does. Iterating
    # land cells put r = R_B/H_MIN on every boundary - ~34x too much drag.
    bnd = usable & ndimage.binary_dilation(land, np.ones((3, 3)))
    for kk in islands:
        req = n_oc + isl_index[kk]
        ring = bnd & ndimage.binary_dilation(lab == kk, np.ones((3, 3)))
        wind = 0.0
        rr, cc = np.where(ring)
        for (i, j) in zip(rr, cc):
            if not usable[i, j]:
                continue
            dxm = R_M * DLAM * max(cosp[i], COS_SAFE)
            for (di, dj, dl, dn) in ((0, 1, dy, dxm), (0, -1, dy, dxm),
                                     (1, 0, dxm, dy), (-1, 0, dxm, dy)):
                i2, j2 = i + di, (j + dj) % MC
                if not (0 <= i2 < MR) or lab[i2, j2] != kk:
                    continue
                c = r_field[i, j] * dl / dn          # WET-side coefficient
                add(req, idx[i, j], c)
                add(req, req, -c)
                # F01-ORIENT REPAIR (R57). The v20 form used here until now
                # was  taux*(-dj)*dl + tauy*(-di)*dl  -- which SWAPS the two
                # components. (di, dj) points from the wet cell INTO the
                # island, so the outward normal is n = (-dj, +di) in (x, y);
                # the LHS above assembles d(psi)/dn with that same outward
                # normal, so the tangent is t = z x n = (-di, -dj) and
                # tau . t = -(taux*di + tauy*dj).
                #
                # The swap made this term IDENTICALLY ZERO for any purely
                # zonal wind that depends only on latitude -- which is exactly
                # the L5 field this port is fed. Proven in
                # test_island_rule_v1.py fixture 2 (analytic 2.680036e+05,
                # old form 0.000000e+00, corrected form exact) and the sign
                # pinned in fixture 7.
                wind += -(taux[i, j] * di + tauy[i, j] * dj) * dl / RHO_W
        rhs[req] = wind

    A = sp.csr_matrix(sp.coo_matrix((vals, (rows, cols)), shape=(N, N)))
    print(f"assembled in {time.time()-t0:.0f}s; solving ...", flush=True)
    v = spsolve(A.tocsc(), rhs)
    psi = np.zeros((MR, MC))
    psi[usable] = v[:n_oc]
    for kk in islands:
        psi[lab == kk] = v[n_oc + isl_index[kk]]

    south_psi = v[n_oc + isl_index[min(islands, key=lambda k: cent[k])]] \
        if islands else 0.0
    out = {"producer": "c1_l4_ocean_repointed_v3.py", "date": str(date.today()),
           "ported_from": "modeling/cearoi_model/scripts/l4_ocean_v20_islands.py",
           "grid": [MR, MC], "n_islands": len(islands),
           "constants": {"R_B": R_B, "R_EDDY": R_EDDY, "R_CHAN": R_CHAN,
                         "K_FD": K_FD, "N_FD": N_FD},
           "adaptations": ["land/bed from the new map", "full-sphere embed",
                           "bed v5 depths", "zonal wind broadcast (DEBT)"],
           "prior_chain_benchmark_OLD_map": {"ACC": 210, "gyres": [102, 68, 137]},
           "psi_range_Sv": [round(float(psi[usable].min() / SV), 1),
                            round(float(psi[usable].max() / SV), 1)],
           "face_contracts_loaded": [f["id"] for f in face_contracts],
           "face_contracts_applied": False,
           "schema": {"psi": "m3/s, barotropic transport streamfunction",
                      "psi_full": "alias of psi for l4_thermocline_v20",
                      "grid": f"{MR}x{MC} full sphere -90..+90",
                      "units": "SI", "producer_version": 2},
           "audit_repairs": ["F01 wet-ring island drag + contour stress",
                             "F02 face contracts loaded (not applied)",
                             "F08 dual key + schema"],
           "known_open": ["F05 no f/H topographic steering",
                          "F09 prescribed zonal wind",
                          "F10 bed v5 predates the R47 trench candidate"],
           "provenance": {"bed": sha256(BED), "winds": sha256(WINDS),
                          "face_report": sha256(FACE)}}
    # F08: write BOTH key names - l4_thermocline_v20 reads `psi_full` and
    # defaults to l4_ocean_v13.npz, so a single new-name key would let a
    # stale file be picked up silently.
    np.savez_compressed(GEN / "psi_annual.npz",
                        psi=psi.astype(np.float32),
                        psi_full=psi.astype(np.float32),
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
