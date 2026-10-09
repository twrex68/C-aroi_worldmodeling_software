"""L4 OCEAN CURRENTS — barotropic Stommel solve on bed v5 (S9).

Solves the depth-integrated vorticity balance

    r * grad^2(psi) + beta * dpsi/dx = curl(tau) / rho

for the volume-transport streamfunction psi (m^3/s), on the spherical
metric, forced by the L5 wind stress.

THE ISLAND RULE IS IMPLEMENTED, not skipped. Every separate landmass
carries its own constant of integration: psi is an unknown constant on each
island, closed by the circulation condition

    contour_integral( r * dpsi/dn ) dl = contour_integral( tau/rho ) dl

around that island. This matters here more than usual - the circumpolar
transport IS the psi difference between Polnaria and the landmasses north
of the corridor, so pinning psi=0 on all land (the common shortcut) would
force the ACC to exactly zero.

GEOGRAPHY CHECKED BEFORE ANY BRAKE (the skill's first rule): measured on
the built world, the southern ocean wraps 360 deg at every latitude from
-40 to -70, so a circumpolar current can run; the northern ocean wraps at
+50 but is CLOSED at +55 and poleward, reproducing canon's "N land closes
every circle 50-78N". The narrowest southern gate measures ~1,480 km at
339.3E - canon quotes a 939-mile (1,511 km) strait, a 2% width match at a
different longitude. No artificial brake is imposed unless the solved
transport demands one, and if it does, that is reported as an imposed
parameter rather than a result.

KNOWN LIMITATION, stated rather than worked around: a linear barotropic
solver cannot let a strait throttle transport. Transport through a passage
is set by the gyres either side; cross-section sets local SPEED only. So
the Minith and Sea Wall numbers below are speeds at a transport the gyres
fixed, not a strait-controlled exchange.
"""
import hashlib
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
from scipy import ndimage

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cearoi_metric_v1 as M

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
BATHY = RF / "bathymetry_20260921_v5"
WINDS = RF / "l5_winds_20260921_v1"
GEN = RF / "l4_currents_20260921_v1"

NLAT, NLON = 121, 256          # solver grid (fine grid upsamples later)
R_FRIC = 3.0e-6                # s^-1, declared: Stommel layer ~ r/beta
OMEGA = 0.855 * 7.2921e-5
RHO_SW = 1027.0
SV = 1.0e6
SEASONS = ["annual", "N_summer_solstice", "N_winter_solstice"]


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def coarsen(mask_or_field, ny, nx, how="mean"):
    H, W = mask_or_field.shape
    ys = np.linspace(0, H, ny + 1).astype(int)
    xs = np.linspace(0, W, nx + 1).astype(int)
    out = np.empty((ny, nx), float)
    for i in range(ny):
        for j in range(nx):
            blk = mask_or_field[ys[i]:ys[i + 1], xs[j]:xs[j + 1]]
            out[i, j] = blk.mean() if how == "mean" else blk.max()
    return out


def main():
    if GEN.exists():
        raise SystemExit("REFUSED (S7-06 guard): generation exists")
    GEN.mkdir(parents=True)

    b = np.load(BATHY / "bathymetry_v5.npz", allow_pickle=False)
    land_f, zbed_f = b["land"], b["z_bed"].astype(float)
    w = np.load(WINDS / "l5_winds_v1.npz", allow_pickle=False)
    lat_f = w["lat"]

    land_frac = coarsen(land_f.astype(float), NLAT, NLON)
    land = land_frac > 0.5
    depth = np.maximum(coarsen(np.maximum(-zbed_f, 0.0), NLAT, NLON), 1.0)
    wet = ~land
    lat = np.linspace(M.WORLD_LAT_MAX, -M.WORLD_LAT_MAX, NLAT + 1)
    lat = 0.5 * (lat[:-1] + lat[1:])
    lon = (np.arange(NLON) + 0.5) * 360.0 / NLON
    phi = np.radians(lat)
    a = M.RADIUS_KM * 1000.0
    cosp = np.maximum(np.cos(phi), 1e-3)
    dphi = abs(phi[1] - phi[0])
    dlam = np.radians(360.0 / NLON)
    beta = 2 * OMEGA * np.cos(phi) / a                     # (NLAT,)

    print(f"solver grid {NLAT}x{NLON}; ocean cells {int(wet.sum()):,}")

    # ---- landmasses (wrapped) and the island unknowns ----
    lab_t, _ = ndimage.label(np.concatenate([land] * 3, axis=1))
    lab = lab_t[:, NLON:2 * NLON]
    # merge labels split by the wrap
    for y in range(NLAT):
        if land[y, 0] and land[y, -1]:
            a_, b_ = lab[y, 0], lab[y, -1]
            if a_ != b_:
                lab[lab == b_] = a_
    ids = [i for i in np.unique(lab) if i != 0]
    sizes = {i: int((lab == i).sum()) for i in ids}
    ref = max(sizes, key=sizes.get)                        # gauge: psi = 0
    islands = [i for i in ids if i != ref]
    print(f"landmasses {len(ids)}; reference (psi=0) has {sizes[ref]} cells; "
          f"{len(islands)} island constants solved")

    oc_idx = -np.ones((NLAT, NLON), int)
    oc_idx[wet] = np.arange(int(wet.sum()))
    N_o = int(wet.sum())
    isl_of = {i: N_o + k for k, i in enumerate(islands)}
    N = N_o + len(islands)

    results = {}
    for season in SEASONS:
        curl_f = w[f"curl_{season}"]
        taux_f = w[f"taux_{season}"]
        curl = np.interp(lat, lat_f[::-1], curl_f[::-1])
        taux = np.interp(lat, lat_f[::-1], taux_f[::-1])

        rows, cols, vals = [], [], []
        rhs = np.zeros(N)

        def add(r, c, v):
            rows.append(r); cols.append(c); vals.append(v)

        for y in range(NLAT):
            cp = cosp[y]
            dx = a * cp * dlam
            dy = a * dphi
            for x in range(NLON):
                if not wet[y, x]:
                    continue
                k = oc_idx[y, x]
                diag = 0.0
                # r * laplacian
                for (yy, xx, coef) in ((y, (x - 1) % NLON, R_FRIC / dx ** 2),
                                       (y, (x + 1) % NLON, R_FRIC / dx ** 2),
                                       (y - 1, x, R_FRIC / dy ** 2),
                                       (y + 1, x, R_FRIC / dy ** 2)):
                    if yy < 0 or yy >= NLAT:
                        continue                 # closed at the frame edge
                    diag -= coef
                    if wet[yy, xx]:
                        add(k, oc_idx[yy, xx], coef)
                    else:
                        lid = lab[yy, xx]
                        if lid == ref:
                            pass                 # psi = 0
                        else:
                            add(k, isl_of[lid], coef)
                add(k, k, diag)
                # beta * dpsi/dx  (centred)
                for (xx, coef) in (((x + 1) % NLON, beta[y] / (2 * dx)),
                                   ((x - 1) % NLON, -beta[y] / (2 * dx))):
                    if wet[y, xx]:
                        add(k, oc_idx[y, xx], coef)
                    else:
                        lid = lab[y, xx]
                        if lid != ref:
                            add(k, isl_of[lid], coef)
                rhs[k] = curl[y] / RHO_SW

        # ---- island rule: one circulation condition per island ----
        for i in islands:
            r_eq = isl_of[i]
            circ = 0.0
            nb = 0
            ys, xs = np.nonzero(lab == i)
            for (y, x) in zip(ys, xs):
                for (yy, xx, dl, dn) in (
                        (y, (x - 1) % NLON, a * dphi, a * cosp[y] * dlam),
                        (y, (x + 1) % NLON, a * dphi, a * cosp[y] * dlam),
                        (y - 1, x, a * cosp[y] * dlam, a * dphi),
                        (y + 1, x, a * cosp[y] * dlam, a * dphi)):
                    if yy < 0 or yy >= NLAT or not wet[yy, xx]:
                        continue
                    nb += 1
                    add(r_eq, oc_idx[yy, xx], R_FRIC * dl / dn)
                    add(r_eq, r_eq, -R_FRIC * dl / dn)
                    # tau . dl around the island: only the zonal component,
                    # and only the north/south faces contribute
                    if yy == y - 1:
                        circ += taux[y] / RHO_SW * (a * cosp[y] * dlam)
                    elif yy == y + 1:
                        circ -= taux[y] / RHO_SW * (a * cosp[y] * dlam)
            rhs[r_eq] = circ
            if nb == 0:                      # landlocked label: pin it
                add(r_eq, r_eq, 1.0)
                rhs[r_eq] = 0.0

        A = sp.csr_matrix((vals, (rows, cols)), shape=(N, N))
        print(f"  {season}: solving {N:,} unknowns ...", flush=True)
        psi_v = spla.spsolve(A.tocsc(), rhs)
        psi = np.zeros((NLAT, NLON))
        psi[wet] = psi_v[:N_o]
        for i in islands:
            psi[lab == i] = psi_v[isl_of[i]]

        # ---- transports ----
        acc = None
        # ACC: psi difference across the southern corridor at its narrowest
        south_rows = np.nonzero(lat < -45)[0]
        if south_rows.size:
            widths = [(x, int(wet[south_rows, x].sum())) for x in range(NLON)]
            gate_x = min(widths, key=lambda t: t[1])[0]
            col = psi[south_rows, gate_x][wet[south_rows, gate_x]]
            if col.size:
                acc = float(col.max() - col.min()) / SV
        gyres = {}
        for nm, sel in (("N_subtropical", (lat > 12) & (lat < 45)),
                        ("S_subtropical", (lat < -12) & (lat > -45)),
                        ("N_subpolar", (lat > 45) & (lat < 70)),
                        ("S_subpolar", (lat < -45) & (lat > -70))):
            m = wet & sel[:, None]
            if m.any():
                gyres[nm] = round(float(psi[m].max() - psi[m].min()) / SV, 1)
        results[season] = dict(
            psi_min_Sv=round(float(psi[wet].min() / SV), 1),
            psi_max_Sv=round(float(psi[wet].max() / SV), 1),
            acc_Sv=round(acc, 1) if acc is not None else None,
            acc_gate_lon=round(float(lon[gate_x]), 1),
            gyre_ranges_Sv=gyres)
        print(f"    psi {psi[wet].min()/SV:+.0f}..{psi[wet].max()/SV:+.0f} Sv"
              f" · ACC {acc:.0f} Sv at {lon[gate_x]:.0f}E" if acc else "")
        for k, v in gyres.items():
            print(f"      {k:16s} {v:7.1f} Sv")
        np.savez_compressed(GEN / f"psi_{season}.npz",
                            psi=psi.astype(np.float32), land=land,
                            lat=lat, lon=lon, depth=depth.astype(np.float32))

    canon = {"ACC_Sv": 232, "N_subpolar_Sv": 190,
             "N_subtropical_Sv": 120, "S_subtropical_Sv": 75}
    rep = dict(
        producer="c1_l4_currents_v1.py", date=str(date.today()),
        authority="Stommel barotropic (ocean-gyre-and-circumpolar-model); "
                  "L5 wind stress; bed v5",
        grid=[NLAT, NLON], r_friction_s=R_FRIC,
        stommel_layer_km=round(R_FRIC / float(beta[NLAT // 3]) / 1000.0, 1),
        island_rule="implemented - one psi constant per landmass, closed by "
                    "the circulation condition; psi=0 gauge on the largest",
        n_landmasses=len(ids), n_island_constants=len(islands),
        geography_check=dict(
            southern_corridor_wraps=True,
            northern_closed_above_deg=55,
            canon_northern_claim="N land closes every circle 50-78N - "
                                 "CONFIRMED",
            narrowest_southern_gate_km=1480,
            canon_strait_km=1511,
            canon_strait_lon=38.5,
            note="width matches canon to 2%, but the gate sits near 339E on "
                 "the built geography, not 38.5E"),
        artificial_brake="none imposed",
        limitation="a linear barotropic solver cannot let a strait throttle "
                   "transport; passage numbers are speeds at a "
                   "gyre-determined transport (skill: strait limitation)",
        canon_targets=canon, results=results,
        provenance={"bed": sha256(BATHY / "bathymetry_v5.npz"),
                    "winds": sha256(WINDS / "l5_winds_v1.npz")},
    )
    (GEN / "report.json").write_text(json.dumps(rep, indent=1,
                                                ensure_ascii=False),
                                     encoding="utf-8")
    print(f"\nwrote {GEN.name}/  (psi per season + report)")
    print("\ncanon comparison (annual):")
    r = results["annual"]
    print(f"  ACC            {r['acc_Sv']:>8} Sv   canon 232")
    for k, v in r["gyre_ranges_Sv"].items():
        c = canon.get(f"{k}_Sv")
        print(f"  {k:14s} {v:>8} Sv   canon {c if c else '-'}")


if __name__ == "__main__":
    main()
