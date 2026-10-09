#!/usr/bin/env python3
"""
c1_climate_stage_freeze_v1.py  --  F08: ONE versioned input graph for the
climate chain, with schemas, units, coordinates, phase times, water-body IDs,
producer/version, status and source hashes.

WHY, AND WHY THIS SHAPE
-----------------------
Audit F08: *"Use one versioned input graph with explicit schemas, units,
coordinates, phase times, water-body IDs, source hashes, producer/version and
status. Reject stale or missing inputs instead of falling back."*

The defects it names are all the same failure — a silent fallback:

  * `l4_thermocline_v13/v14.py` do `SRC = os.environ.get("L4SRC",
    "l4_ocean_v13.npz")`. A consumer that forgets the variable silently reads
    a v13 file and reports a v20 result.
  * `q_ocean` still carries v17/v19 defaults.
  * B_SEA is 15 in the legacy runner, 3.1 standalone in `sea_temperature_v20`,
    and 15 again in `q_ocean` — the same symbol with two values depending on
    how it is invoked.

THIS IS NOT A NEW PATTERN. The project already solved this for the TERRAIN
stage under R32/R34-2 (DT-01, DT-02): `c1_detail_stage_freeze_v1.py` hashes
every input into one frozen manifest, and `cearoi_districts_loader_v1.py` is a
no-default loader for which a hash mismatch is a REFUSAL for every purpose.
This file is that same discipline applied to the climate chain, deliberately
rather than a second invented mechanism.

WHAT A FREEZE IS
----------------
Immutable. Changes mean a NEW freeze, never an edit. Any climate-stage
producer records this freeze's own sha256 in its report, so a result can
always be traced to the exact inputs that produced it.

Run:  python c1_climate_stage_freeze_v1.py
"""

import argparse
import hashlib
import json
from datetime import date
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
SCRIPTS = PROJECT / "v3_new_world/modeling/scripts"
OUT_DEFAULT = RF / "climate_stage_freeze_20260922_v16.json"   # v6 of this script: R72 M0 release lock


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def npz_schema(p):
    """Record what is actually IN the file, so a consumer's expectation can be
    checked against reality rather than against a comment."""
    z = np.load(p, allow_pickle=False)
    out = {}
    for k in z.files:
        a = z[k]
        out[k] = dict(shape=list(a.shape), dtype=str(a.dtype))
    return out


# ---------------------------------------------------------------- the graph
# Each entry declares what the file IS, not merely where it is. `status`
# follows the manifest's vocabulary: approved (author), validated (measured,
# no sign-off), candidate, provisional.
import os
COUPLED_GEN = os.environ.get("FREEZE_COUPLED", "l4_ocean_ebm_couple_20260922_v3_r69_sth")  # v4 of this script
AIR2D_GEN = os.environ.get("FREEZE_AIR2D", "l4_air2d_20260922_v4_r69_sth")   # R70-9: v8 registers the lagged-winds re-run
GRAPH = [
    dict(
        name="world_stitch",
        path=RF / "world_stitch_20260921_v1/world_stitch_v1.npz",
        producer="c1_world_stitch_v1.py", version="20260921_v1",
        status="approved", authority="R40-2 (eleven sheets signed off)",
        coordinates=dict(frame="equirectangular", grid=[481, 1024],
                         lat_range=[-84.375, 84.375], lon_range=[0, 360],
                         row0="+84.375 deg", lon0="0 degE increasing east"),
        units=dict(elev="m above sea level", land="bool", owner="uint8 sheet id"),
        notes="the approved geography; poleward of +/-84.375 is off-frame",
    ),
    dict(
        name="bed",
        path=RF / "bathymetry_20260922_v7/bathymetry_v7.npz",
        producer="c1_bathymetry_stageb_v7.py", version="20260922_v7",
        status="approved", authority="R56-1 (gate 10 visual sign-off)",
        coordinates=dict(frame="equirectangular", grid=[481, 1024],
                         lat_range=[-84.375, 84.375]),
        units=dict(z_bed="m, NEGATIVE below sea level", d_coast="km",
                   sea_tag="int water-body id"),
        notes="F03 trench far field repaired, third deep on the Karas Guran "
              "subtropical margin, D13 seam closed. Ocean mean 3,834 m, "
              "deepest -12,000 m (both canon, held exactly).",
    ),
    dict(
        name="winds",
        path=RF / "l5_winds_20260922_v6/l5_winds_v6.npz",
        producer="c1_l5_winds_v6.py", version="20260922_v6",
        status="approved", authority="R71-2a (author: adopt lag and highs); v4 = R70-9, v3 = R58-2",
        coordinates=dict(frame="equirectangular", grid=[481, 1024],
                         lat_range=[-84.375, 84.375]),
        units=dict(taux="N/m2, phase-integrated, eastward positive",
                   tauy="N/m2, phase-integrated, northward positive",
                   curl="N/m3", taux_phases="N/m2 per phase",
                   solar_longitudes_rad="rad from the N vernal equinox"),
        phase_times=dict(n_phases=16, phase_length_Ed=38.75, year_Ed=620.0,
                         basis="R51-2", equal_in="TIME, not solar longitude"),
        notes="stress is mean over phases of rho*Cd*|U|*U as a VECTOR. It is "
              "NOT the stress at the mean wind, and NOT taux_annual: those "
              "run -43% and +28.8% respectively.",
    ),
    dict(
        name="passage_contracts",
        path=RF / "bathymetry_20260921_v2/report.json",
        producer="c1_bathymetry_stageb_v2.py", version="20260921_v2",
        status="approved", authority="R42-1 (authored throat)",
        units=dict(sill_depth_m="m below sea level",
                   passable_width_km="km"),
        water_body_ids=["PASS-MINITH"],
        notes="R42-1's rule: L4 consumes THIS, not the raster cells there. "
              "Applied via cearoi_passages_v1 (R59), not merely loaded.",
    ),
    dict(
        name="polar_handoff",
        path=RF / "polnaria_world_20260919_v3/report.json",
        producer="c1_polnaria_to_world_v3.py", version="20260919_v3",
        status="approved", authority="R6, R33-2",
        notes="Polnaria's off-grid polar third. D04 is OPEN: the physics "
              "adapter still uses a flat 500 m land cap rather than this.",
    ),
    dict(
        name="physics_mask",
        path=RF / "physics_mask_20260922_v1/physics_mask_v1.npz",
        producer="c1_physics_mask_v1.py", version="20260922_v1",
        status="validated", authority="R61 (D03/D04)",
        coordinates=dict(frame="equirectangular", grid=[481, 1024],
                         lat_range=[-84.375, 84.375]),
        units=dict(f_dry="fraction of cell area", f_lake="fraction",
                   f_ocean="fraction", a_dry_km2="km2"),
        notes="fraction-aware from the NATIVE masks; dry+fresh 154.81 vs "
              "accepted 155.13 M sq mi (0.21%). South cap land fraction "
              "0.99022 is applied by the consumer (off-frame).",
    ),
    dict(
        name="ocean_psi",
        path=RF / "l4_ocean_20260922_v7_exp_sth/psi_annual.npz",
        producer="c1_l4_ocean_repointed_v7.py (flat mode = v6 physics)", version="20260922_v7_exp_sth",
        status="approved", authority="R71-2a (on winds v6); v6_base = R63-5",
        coordinates=dict(frame="full sphere", grid=[656, 1312],
                         lat_range=[-90, 90]),
        units=dict(psi="m3/s, barotropic transport streamfunction, gauge 0 "
                       "on the body containing the south pole",
                   H_m="m water column", land="bool"),
        notes="net circumpolar +259.0 Sv; ACC gate 144.3 Sv; subtropical gyres 123/107/85 N, "
              "127/84/72 S (R71-1; v6_base was 176.7 / 132.2). psi's "
              "ZERO IS A GAUGE - consumers needing absolute psi (LPS) must "
              "reference it to each basin's eastern boundary.",
    ),
    # --- R69 baseline (v2 of this script, 2026-09-22) --------------------------
    dict(
        name="climate_coupled",
        path=RF / COUPLED_GEN / "coupled_v1.npz",
        producer=("c1_l4_ocean_ebm_couple_v3.py" if "_v3_" in COUPLED_GEN else "c1_l4_ocean_ebm_couple_v2.py"),
        version=COUPLED_GEN.replace("l4_ocean_ebm_couple_", ""),
        status="approved", authority="R71-2a (lag + highs, NO upwelling); star/greenhouse R69-4",
        coordinates=dict(frame="full sphere", grid=[656, 1312], lat_range=[-90, 90]),
        units=dict(SST="C annual, overflow zonal anomaly applied", T_env="C",
                   Q_ocean="W/m2 zero-sum", T_ebm="C on the EBM sin-lat grid"),
        notes="star 2.2194 Lsun, greenhouse 1.065, D_mid 0.80, B_SEA 15; mean 14.40 C",
    ),
    dict(
        name="air2d",
        path=RF / AIR2D_GEN / "air2d_v1.npz",
        producer=("c1_l4_air2d_v4.py" if "_v4_" in AIR2D_GEN else "c1_l4_air2d_v3.py"),
        version=AIR2D_GEN.replace("l4_air2d_", ""),
        status="approved", authority="R69-4",
        coordinates=dict(frame="full sphere", grid=[656, 1312], lat_range=[-90, 90]),
        phase_times=dict(n_phases=16, phase_length_Ed=38.75, year_Ed=620.0,
                         origin="perihelion", basis="R51-2"),
        units=dict(T_surface_phases="C surface air, lapse applied on land",
                   rec_ocean_phases="C zonal EBM ocean column", rec_land_phases="C zonal land column",
                   lapse_land="K removed over land", elev="m"),
        notes="C_land 6.0e7 (Earth-benchmarked); lambda_air 10 m/s / 900 km",
    ),
    dict(
        name="precip",
        path=RF / "l6_precip_20260922_v8_sth/l6_precip_v1.npz",
        producer="c1_l6_precip_v8.py", version="20260922_v8_sth",
        status="approved", authority="R71-2a",
        coordinates=dict(frame="full sphere", grid=[656, 1312], lat_range=[-90, 90]),
        phase_times=dict(n_phases=16, phase_length_Ed=38.75, origin="perihelion", basis="R51-2"),
        units=dict(P_rate_phases="mm per 360 Earth days (Koppen basis, Earth-analog RATE)",
                   P_cearoi_year="mm per 620-Ed year", f_lake="freshwater fraction"),
        notes="F07 rescale REMOVED; storm track 1/2 ITCZ; lagged circulation; slopes 100 km; "
              "smoothed monsoon reference; land rate 775 mm / 360 Ed (Earth ~789)",
    ),
    dict(
        name="koppen",
        path=RF / "l7_koppen_20260922_v3_sth/l7_koppen_v1.npz",
        producer="c1_l7_koppen_v3.py", version="20260922_v3_sth",
        status="approved", authority="R71-2a, R71-2c (desert 4.7% accepted)",
        coordinates=dict(frame="full sphere", grid=[656, 1312], lat_range=[-90, 90]),
        units=dict(code="int class id (see legend JSON)", T_windows="C", P30_windows="mm per 30 Ed"),
        notes="R51-2 calendar 20 x 30 Ed + 20 Ed; freshwater excluded; A 8.8 B 26.5 C 21.9 D 39.9 E 3.0",
    ),
    # --- R72 (M0): what v15 missed ------------------------------------------
    dict(
        name="thermal_core",
        path=RF / "l4_thermal_core_20260922_v3_sth/thermal_core_v1.npz",
        producer="c1_l4_thermal_core_v3.py", version="20260922_v3_sth",
        status="approved", authority="R71-2a (adopted); absent from v15 (R72 correction)",
        coordinates=dict(frame="full sphere", grid=[656, 1312], lat_range=[-90, 90]),
        units=dict(u="m/s layer velocity", v="m/s", h="m thermocline", SST="C"),
        notes="read by the coupling by DIRECT PATH (--core); u, v, h derived from the R55 profile "
              "and HELD under R69 (declared)",
    ),
    dict(
        name="lag_seed_air2d",
        path=RF / "l4_air2d_20260922_v3_r69_w4/air2d_v1.npz",
        producer="c1_l4_air2d_v3.py", version="20260922_v3_r69_w4",
        status="approved", authority="R70-9 / R71-2a: the historical input winds v6 derived its lag from",
        coordinates=dict(frame="full sphere", grid=[656, 1312], lat_range=[-90, 90]),
        units=dict(rec_ocean_phases="C", rec_land_phases="C"),
        notes="winds v6 lag = 123.889 Ed (circulation) / 107.609 Ed (land) from this file's EBM "
              "columns; pass it explicitly for exact replay (the default freeze no longer selects it)",
    ),
    # --- libraries whose behaviour the results depend on --------------------
    dict(name="lib_metric", path=SCRIPTS / "cearoi_metric_v1.py",
         producer="-", version="v1", status="validated",
         notes="RADIUS_KM corrected to 10,512.07 at R53-3; 9 fixtures green"),
    dict(name="lib_passages", path=SCRIPTS / "cearoi_passages_v1.py",
         producer="-", version="v1", status="validated",
         notes="F02; proven resolution-independent in test_passages_v1.py"),
    dict(name="lib_noise", path=SCRIPTS / "cearoi_noise_v1.py",
         producer="-", version="v1", status="validated",
         notes="periodic_x added for D13; DEFAULT PATH UNCHANGED so approved "
               "terrain still reproduces bit-for-bit; 4 fixtures green"),
    dict(name="solver_l4", path=SCRIPTS / "c1_l4_ocean_repointed_v7.py",  # production: v7 --topo flat (R67-2)
         producer="-", version="v7", status="candidate",
         notes="R63: polar hole and sub-floor landmasses freed from the "
               "gauge (v5 forced zero net circumpolar transport)"),
]

# Constants whose value has differed between call paths. F08 names B_SEA
# explicitly: 15 in the legacy runner, 3.1 standalone in sea_temperature_v20,
# 15 again in q_ocean. Recording the value AND its source makes a silent
# divergence impossible; an unresolved one is declared, not averaged.
CONTESTED_CONSTANTS = [
    dict(symbol="B_SEA", values={"legacy runner": 15.0,
                                 "sea_temperature_v20 standalone": 3.1,
                                 "q_ocean": 15.0},
         status="UNRESOLVED", units="W/m2/K",
         note="F08. The prior hydraulic/absorption agreement that motivated 15 "
              "was established on the OLD map and does not validate the new "
              "one. Must be set explicitly by whichever producer uses it; no "
              "default is permitted."),
    dict(symbol="L4SRC", values={"l4_thermocline_v13/v14 default":
                                 "l4_ocean_v13.npz"},
         status="FORBIDDEN", units="-",
         note="F08. An environment-variable default that silently reads a v13 "
              "field while the report claims v20. The loader refuses any "
              "input not named explicitly."),
    dict(symbol="R_B / R_EDDY", values={"carried from v20": "4.3e-3 / 2.0e-7"},
         status="MODEL PARAMETERS, not planetary constants",
         units="various",
         note="F08 is explicit that these are tunable model choices and may "
              "not be treated as immutable."),
]


def _code_closure_entries():
    """R72: every local source file of the R71 chain producers (from the release dossier)."""
    import json as _j
    dp = PROJECT / "v3_new_world/modeling/releases/R71/dossier.json"
    if not dp.exists():
        raise SystemExit("REFUSED: run c1_release_dossier_r71_v1.py first (the dossier defines the closure)")
    have = {Path(g["path"]).name for g in GRAPH}
    out = []
    for c in _j.loads(dp.read_text(encoding="utf-8"))["code_closure"]:
        f = Path(c["file"]).name
        if f in have:
            continue
        out.append(dict(name="code_" + f.replace(".py", ""), path=SCRIPTS / f, producer="-",
                        version=f.replace(".py", "").split("_")[-1], status="validated",
                        notes="R72 code-closure member of the R71 release (see releases/R71/dossier.json)"))
    return out


def main():
    GRAPH.extend(_code_closure_entries())
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(OUT_DEFAULT))
    ap.add_argument("--override", action="append", default=[],
                    metavar="NAME=PATH[@version]",
                    help="R66-6 EXPERIMENT freezes only: replace an entry's file; "
                         "the entry's status becomes 'experiment'. Requires an "
                         "--out whose name contains '_exp_'.")
    a = ap.parse_args()
    out = Path(a.out)
    if a.override and "_exp_" not in out.stem:
        raise SystemExit("REFUSED: --override is for EXPERIMENT freezes only; "
                         "the --out name must contain '_exp_'")
    for ov in a.override:
        nm, rest = ov.split("=", 1)
        pth, _, ver = rest.partition("@")
        hit = [g for g in GRAPH if g["name"] == nm]
        if not hit:
            raise SystemExit(f"REFUSED: --override names unknown entry {nm!r}")
        g = hit[0]
        g["path"] = (PROJECT / pth) if not Path(pth).is_absolute() else Path(pth)
        g["producer"] = "EXPERIMENT (R66-6)"
        g["version"] = ver or Path(pth).parent.name
        g["status"] = "experiment"
        g["authority"] = "R66-6: D08 ridge experiment (author: finish the physics)"
        g["notes"] = "EXPERIMENT input - never for production; see derivation 35"
    if out.exists():
        raise SystemExit(f"REFUSED: freeze exists ({out.name}). Freezes are "
                         f"immutable; issue a NEW one with --out.")

    entries, missing = [], []
    print("=" * 74)
    print("CLIMATE-STAGE INPUT FREEZE (F08)")
    print("=" * 74)
    for g in GRAPH:
        p = Path(g["path"])
        if not p.exists():
            missing.append(g["name"])
            print(f"  MISSING  {g['name']:20s} {p}")
            continue
        e = {k: v for k, v in g.items() if k != "path"}
        e["path"] = str(p.relative_to(PROJECT)).replace("\\", "/")
        e["sha256"] = sha256(p)
        e["bytes"] = p.stat().st_size
        if p.suffix == ".npz":
            e["schema"] = npz_schema(p)
        entries.append(e)
        print(f"  {g['status']:10s} {g['name']:20s} {e['sha256'][:12]}  "
              f"{e['bytes']:>12,} B")

    if missing:
        raise SystemExit(f"REFUSED: {len(missing)} input(s) missing: {missing}. "
                         f"A freeze with holes is worse than no freeze.")

    doc = dict(
        schema_version=1,
        id=out.stem,
        date=str(date.today()),
        authority="audit F08; pattern reused from the TERRAIN-stage freeze "
                  "(R32/R34-2, DT-01/DT-02) rather than newly invented",
        rule="Immutable. A changed input after the freeze is a REFUSAL, not a "
             "warning. No consumer may default a missing input.",
        entries=entries,
        contested_constants=CONTESTED_CONSTANTS,
        open_debt=[
            "D03 - the physics land mask is not fraction-aware "
            "(31.5% resampled vs the accepted 28.9%)",
            "D04 - the south cap is flat land at 500 m, not native Polnaria",
            "F05 - no f/H topographic steering in the L4 operator",
        ],
    )
    out.write_text(json.dumps(doc, indent=1), encoding="utf-8")
    print(f"\n{len(entries)} inputs frozen -> {out.name}")
    print(f"freeze sha256: {sha256(out)[:16]}...")
    print("\nCONTESTED CONSTANTS recorded, not silently resolved:")
    for c in CONTESTED_CONSTANTS:
        print(f"  {c['symbol']:16s} {c['status']}")


if __name__ == "__main__":
    main()
