"""L4 ocean — the v20 solver RE-POINTED at the new map, v7 (= v6 + F05 f/H, R66-6).

=== v7 (R66-6, D08): F05 -- depth-aware f/H steering, and experiment freezes ===
v7 = v6 + four things, with v6's behaviour reproduced EXACTLY in --topo flat
(regression-tested against l4_ocean_20260922_v6_base):

1. --freeze / --purpose: every input through the loader from a named freeze;
   purpose 'experiment' admits the D08 ridge bed from an _exp_ freeze only.
2. --topo fh: the homogeneous barotropic vorticity equation WITH topography,
   derived by curling the depth-integrated momentum equation divided by H:
       J(psi, f/H) + div( (r/H) grad psi ) = curl( tau / (rho H) )
   multiplied through by the local H so that for uniform H it reduces
   term-by-term to v6's  beta psi_x + r lap psi = curl(tau)/rho :
       H J(psi, q) + r lap psi = curl(tau)/rho - (grad H x tau)_z/(rho H)
   with q = f/H_e. The friction term keeps v6's non-conservative form r lap psi
   (the grad(r/H).grad(psi) term is omitted, as in v6): ONE LEVER, the J term. The island rule is the circulation integral of the same
   momentum/H, so its drag and wind terms are both divided by the local H.
3. H_e, the depth the flow FEELS: min(H, H_c), smoothed 100 km over ocean
   (normalized convolution, so coasts do not see land as a cliff).
   WHY A CAP EXISTS AT ALL: a homogeneous model OVER-STEERS. Stratification
   shields the wind-driven upper ocean from most bottom relief (baroclinic
   compensation / JEBAR; Holland 1967), which is why flat-bottom Sverdrup gyres
   match observation better than homogeneous topographic ones. H_c is not
   knowable from this model; it is BRACKETED (full depth vs capped), never tuned.
4. HYBRID differencing of the J term: centred where the cell Peclet number
   |a| d / (2 H r_e) <= 1, upwind where it exceeds 1. Topographic beta over a
   slope is 10-100x planetary beta, and a centred first-order term then rings;
   upwinding keeps the sign structure of an M-matrix. For flat bottom P ~ 0.2,
   so it is centred -- which is why a uniform-depth fh run must reproduce flat.

v6 (R63) REMOVES AN ARTIFICIAL ZERO-CIRCUMPOLAR CONSTRAINT. The first v5
solve returned psi = 0.000 Sv, spread 0.000, along the entire north-pole
row: the net eastward transport across every meridian was EXACTLY zero.
Cause: the pole row (89.86 N) is ocean but |cos lat| <= COS_SAFE excludes it
from the unknowns, so it sat at psi = 0 -- the SAME value as the south
gauge. Two boundaries at one psi carry no net flow between them, so the
pole-to-pole transport, i.e. the ACC, was forced to zero by construction.
The 258 sub-floor landmasses (< MIN_ISLAND_CELLS) were likewise pinned to
psi = 0 WITH the gauge. The legacy l4_ocean_v20_islands.py has both.
v6 gives the polar hole and EVERY landmass its own free constant and
island-rule row; only the body containing the south pole is the gauge.

v5 (R62) adds, before the first run: the F01 DIAGNOSTICS the audit found missing
(solve residual, per-island residuals, a physically defined ACC section, gyre
transports as delta-psi along zonal ocean segments); consumption of the D03
fraction-aware physics mask for the wet/dry test; passage contracts routed
through the F08 loader; a --rb-scale lever for the R51-4 (a) friction
sensitivity; and report metadata rewritten to match what the file does.

NOT RUN. The author directed: "re point the chain, do not run yet, but note
it in your audits." This file is the re-pointing; it refuses to execute
without an explicit --run flag.

REPAIRS THROUGH v4, each reproduced at source before being adopted:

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
  * F02 (v4, R58) - the Minith face contract was written into the bed report
    and then never read by the solver; v2 loaded it but still solved on the
    raster. v4 APPLIES it: `cearoi_passages_v1` locates the passage on the
    solver grid, measures the raster's own cross-section and rescales the
    channel depths so the passage carries the CONTRACTED cross-section.
    This matters more than it sounds. The raster's own answer for Minith is
    18.5e6 m2 at 481x1024, 21.9e6 at 240x512 and 45.8e6 at 160x256 - a factor
    of 2.5 across resolutions, and the correction even changes SIGN. Without
    the contract, Minith's exchange depends on which grid you solve on.
    Proven resolution-independent in test_passages_v1.py.
  * F08 - the output key was `psi` on a new grid while `l4_thermocline_v20`
    expects `psi_full` and defaults to `l4_ocean_v13.npz`. v2 writes BOTH
    keys plus an explicit schema block (producer, version, grid, units,
    source hashes) so a downstream default cannot silently pick up an old
    file.

Still open and NOT fixed here: F05 (the operator has no f/H topographic
steering, so it cannot test the ridge's isobath mechanism), F08 (the
versioned input graph is not built - inputs are pinned by path), D03 (the
physics land mask is not fraction-aware) and D04 (the south cap is flat land
at 500 m rather than native Polnaria).

WHAT THIS IS. A port of `modeling/cearoi_model/scripts/l4_ocean_v20_islands.py`
(2026-09-15, chain v20) onto the post-redraw world. The PHYSICS and the
CONSTANTS are carried over unchanged — barotropic Stommel, Godfrey island
rule, depth-dependent friction, direct sparse LU. Only the inputs and the
frame change.

WARNING - THE LEGACY BENCHMARK IS WITHDRAWN (R57-2). The prior chain's
ACC 210 Sv and gyres 102/68/137 Sv may NOT be used to validate anything
produced here. Two independent reasons: Polnaria is 4.33 M sq mi against the
14.81 they were solved with, AND they were computed with the swapped-component
island forcing this file repairs - so they were not right for the old map
either. Landing near them confirms nothing.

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

 3. BATHYMETRY comes from bed v7 (R56: F03 trench far field repaired, the
    third deep moved to the Karas Guran subtropical margin, D13 longitude
    seam closed, gate 10 signed off). H_m is the depth field, so the
    depth-dependent friction r = R_B/H_m reads the new bed - shallow seas
    get more drag, as they should.

 4. WINDS come from winds v3 (R58): a true 2-D VECTOR field on R51-2's 16
    phases, with stress integrated as mean(rho*Cd*|U|*U) over the phases.
    v1-v3 of this port consumed `taux_annual` from a ZONAL winds v1 built at
    21 deg obliquity, with tauy set to zero. Three separate defects: the
    obliquity (D01), the stress computed FROM the annual-mean wind rather
    than averaged over phases (+28.8% high), and the total absence of
    meridional stress. |tauy| is now 12.1% of |taux| and 12x stronger over
    land than ocean - the monsoon a zonal field cannot carry.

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
import cearoi_passages_v1 as PASSAGES
import cearoi_climate_loader_v1 as CL

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
BED = RF / "bathymetry_20260922_v7/bathymetry_v7.npz"   # F03+F10+D13, gate 10 signed (R56)
WINDS = RF / "l5_winds_20260922_v3/l5_winds_v3.npz"     # D01 + F09: 2-D, 16-phase
POLN = RF / "polnaria_world_20260919_v3/report.json"
GEN_ROOT = RF  # per-variant dirs: l4_ocean_20260922_v5_<tag>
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


FREEZE_PATH, PURPOSE = None, "solve"


def main(run, rb_scale=1.0, tag="base", freeze=None, purpose="solve", topo="flat",
         hc=None, uniform_test=False, island_weight="auto"):
    global FREEZE_PATH, PURPOSE
    FREEZE_PATH, PURPOSE = (Path(freeze) if freeze else None), purpose
    GEN = GEN_ROOT / f"l4_ocean_20260922_v7_{tag}"
    if not run:
        print(__doc__.strip().split("\n\n")[0])
        print("\nRE-POINTED, NOT RUN (ADQ-36). Inputs resolved below; pass "
              "--run to execute.\n")
        for nm, p in (("bed", BED), ("L5 winds", WINDS),
                      ("polar handoff", POLN)):
            print(f"  {nm:16s} {'OK ' if p.exists() else 'MISSING '}{p.name}")
        print(f"\n  solve grid      {MR}x{MC}")
        print(f"  friction        r = R_B/H + R_EDDY + R_CHAN*w_fd  "
              f"(R_B={R_B}, R_EDDY={R_EDDY}, R_CHAN={R_CHAN})")
        print(f"  island floor    {MIN_ISLAND_CELLS} cells")
        print(f"  gauge           south-polar cap")
        print("\n  REPAIRS THROUGH v4 (each reproduced at source):")
        print("    F01  island drag on the WET ring (was ~34x too large)")
        print("    F01-ORIENT (R57) the island-rule TANGENT expression had the "
              "two stress\n         components SWAPPED, making the wind term "
              "IDENTICALLY ZERO for a purely\n         zonal wind. Proven in "
              "test_island_rule_v1.py; repaired here.")
        print("    F02  (R58) passage contracts APPLIED to H_m, not merely "
              "loaded.\n         Proven resolution-independent in "
              "test_passages_v1.py.")
        print("    F03/F10/D13 (R56) bed v7: trench far field fixed, third deep "
              "moved to\n         the Karas Guran subtropical margin, longitude "
              "seam closed.")
        print("    F09/D01 (R58) winds v3: 2-D vector stress, 16 R51-2 phases, "
              "integrated\n         as mean(rho*Cd*|U|*U). Was taux_annual from "
              "a ZONAL winds v1 at 21 deg\n         obliquity, +28.8% high, "
              "with tauy = 0.")
        print("    F08  writes psi AND psi_full + an explicit schema")
        print("\n  STILL OPEN, stated not hidden:")
        print("    F05  no f/H topographic steering - cannot test the "
              "ridge's isobath mechanism")
        print("    F08  the versioned input graph is not built; inputs are "
              "pinned by path here")
        print("    D03  physics land mask is not fraction-aware "
              "(31.5% vs the accepted 28.9%)")
        print("    D04  the south cap is flat land at 500 m, not native "
              "Polnaria")
        print("\n  THE LEGACY BENCHMARK IS WITHDRAWN (R57-2). ACC 210 Sv and "
              "gyres 102/68/137\n  may NOT be used to validate anything here. "
              "Two independent reasons: Polnaria\n  is 4.33 M sq mi against the "
              "14.81 they were solved with, AND they were built\n  with the "
              "swapped-component island forcing above - so they were not right "
              "for\n  the old map either. Landing near them confirms nothing.")
        return

    if GEN.exists():
        raise SystemExit("REFUSED (S7-06 guard): generation exists")
    t0 = time.time()
    GEN.mkdir(parents=True)

    # ---- F08: every input comes through the no-default loader ------------
    # Paths are NOT read directly any more. The loader verifies each input
    # against the climate-stage freeze and REFUSES a stale, missing,
    # schema-mismatched or insufficiently-signed input rather than falling
    # back - which is the failure F08 found throughout the legacy chain
    # (`SRC = os.environ.get("L4SRC", "l4_ocean_v13.npz")`).
    b, bed_meta = CL.load("bed", purpose=PURPOSE, freeze_path=FREEZE_PATH,
                          expect_keys=["z_bed", "land"])
    print(f"  F08 bed    {bed_meta['version']} [{bed_meta['status']}] "
          f"{bed_meta['sha256'][:12]}")
    land_w, zbed_w = b["land"], b["z_bed"].astype(np.float64)
    # adaptation 2: north cap ocean (R6-2), south cap land (Polnaria off-grid)
    land_f = to_full_sphere(land_w.astype(np.float32), 0.0, 1.0)
    bath_f = to_full_sphere(zbed_w, -4000.0, 500.0)

    # ---- D03 (R62): the wet/dry test comes from the FRACTION-AWARE mask ----
    # The dilated stitch marks a cell land if ANY native pixel in it is land,
    # which narrows every strait and channel the ocean sees. The physics mask
    # (R61) carries true dry + freshwater fractions from the native sheets.
    # South cap: its measured land fraction 0.99022 (D04), north cap ocean.
    pm, pm_meta = CL.load("physics_mask", purpose=PURPOSE, freeze_path=FREEZE_PATH,
                          expect_keys=["f_dry", "f_lake"])
    print(f"  F08 mask   {pm_meta['version']} [{pm_meta['status']}] "
          f"{pm_meta['sha256'][:12]}")
    f_land_w = (pm["f_dry"] + pm["f_lake"]).astype(np.float32)
    f_land_f = to_full_sphere(f_land_w, 0.0, 0.99022)
    land_dilated = down(land_f) > 0.5            # kept ONLY for the report
    land = down(f_land_f) > 0.5
    H_m = np.clip(-down(bath_f), H_MIN, H_MAX)
    ocean = ~land
    mask_note = dict(
        land_frac_dilated=round(float(land_dilated.mean()), 4),
        land_frac_physics=round(float(land.mean()), 4))
    print(f"  wet/dry: land fraction {mask_note['land_frac_dilated']:.4f} "
          f"(dilated stitch) -> {mask_note['land_frac_physics']:.4f} "
          f"(physics mask)")

    # ---- F02: APPLY the passage contracts (not merely load them) ---------
    # R42-1's rule is "L4 consumes THIS, not the raster cells at this
    # location", and until now the port loaded the contract and then solved on
    # the raster anyway. The raster is not a usable stand-in: measured on bed
    # v7, its own Minith cross-section reads 18.5e6 m2 at 481x1024, 21.9e6 at
    # 240x512 and 45.8e6 at 160x256 -- a factor of 2.5 across resolutions, and
    # the correction even changes SIGN (x1.62 at the finest grid, x0.66 at the
    # coarsest). Without the contract the answer for Minith depends on which
    # grid you happen to solve on.
    LAT_SOLVE = np.linspace(90 - 90 / MR, -90 + 90 / MR, MR)
    LON_SOLVE = np.arange(MC) * 360.0 / MC
    ns_km_solve = (180.0 / MR) * M.KM_PER_DEG
    ew_km_solve = (360.0 / MC) * M.KM_PER_DEG * np.cos(np.radians(LAT_SOLVE))
    passage_log = []
    _pc, _pc_meta = CL.load("passage_contracts", purpose=PURPOSE, freeze_path=FREEZE_PATH)
    FACE_PATH = PROJECT / _pc_meta["path"]
    for _c in PASSAGES.load_contracts(FACE_PATH):
        _loc = PASSAGES.locate(_c, LAT_SOLVE, LON_SOLVE, land, H_m,
                               ns_km_solve, ew_km_solve)
        H_m, _scale = PASSAGES.apply_to_depth(_c, _loc, H_m)
        H_m = np.clip(H_m, H_MIN, H_MAX)
        _eff = PASSAGES.effective_area(_loc, H_m, ns_km_solve, ew_km_solve)
        passage_log.append(dict(
            id=_c["id"], orientation=_loc["orientation"],
            cells=len(_loc["cells"]),
            raster_width_km=round(_loc["raster_width_km"], 1),
            contract_width_km=_c["passable_width_km"],
            raster_area_m2=round(_loc["raster_area_m2"]),
            contract_area_m2=round(_loc["contract_area_m2"]),
            scale_applied=round(_scale, 4),
            effective_area_after_clip_m2=round(_eff),
        ))
        print(f"  F02 {_c['id']}: raster {_loc['raster_width_km']:.0f} km / "
              f"{_loc['raster_area_m2']:,.0f} m2  ->  contract "
              f"{_loc['contract_area_m2']:,.0f} m2  (x{_scale:.3f})")
    print(f"passage contracts APPLIED: {[p['id'] for p in passage_log]}")
    face_contracts = json.loads(FACE_PATH.read_text(encoding="utf-8")).get(
        "face_contracts", [])
    print(f"face contracts loaded: {[f['id'] for f in face_contracts]} "
          f"(APPLIED to H_m above - F02 closed)")

    # D01 + F09 (v4): a true 2-D, 16-phase, PHASE-INTEGRATED stress field.
    # v3 and earlier consumed `taux_annual` from a ZONAL l5 field and set
    # tauy = 0. Three separate problems, all now closed:
    #   * it was winds v1, built at 21 deg obliquity (D01);
    #   * `taux_annual` is the stress computed FROM the annual-mean wind,
    #     which ran +28.8% high against the mean of per-phase stresses (F09);
    #   * tauy = 0 removed land-sea contrast and any monsoon entirely, and
    #     under the pre-R57 island expression it also made the island-rule
    #     right-hand side identically zero.
    # winds v3 supplies taux/tauy already integrated as mean(rho*Cd*|U|*U)
    # over the 16 R51-2 phases, on the world grid, so only a regrid is needed.
    w, wind_meta = CL.load("winds", purpose=PURPOSE, freeze_path=FREEZE_PATH,
                           expect_keys=["taux", "tauy", "curl", "lat"])
    print(f"  F08 winds  {wind_meta['version']} [{wind_meta['status']}] "
          f"{wind_meta['sha256'][:12]}  "
          f"{wind_meta['phase_times']['n_phases']} phases")
    lat_w = w["lat"]
    LATm = np.linspace(90 - 90 / MR, -90 + 90 / MR, MR)

    def regrid(field2d):
        """world (H,W) -> solver (MR,MC): interpolate in latitude, then in
        longitude. The wind grid is the stitched world frame, truncated at
        +/-84.375 deg, so poleward rows take the edge value."""
        Hs, Ws = field2d.shape
        src_lon = np.arange(Ws) * 360.0 / Ws
        dst_lon = np.arange(MC) * 360.0 / MC
        inlon = np.empty((Hs, MC))
        for r in range(Hs):
            inlon[r] = np.interp(dst_lon, src_lon, field2d[r], period=360.0)
        out = np.empty((MR, MC))
        for c in range(MC):
            out[:, c] = np.interp(LATm, lat_w[::-1], inlon[::-1, c])
        return out

    taux = regrid(w["taux"])
    tauy = regrid(w["tauy"])
    curl = regrid(w["curl"])

    phi = np.radians(LATm)
    cosp = np.cos(phi)
    DLAM = np.radians(360.0 / MC)
    DPHI = np.radians(180.0 / MR)
    beta = 2 * OMEGA * cosp / R_M
    usable = ocean & (np.abs(cosp) > COS_SAFE)[:, None]
    dy = R_M * DPHI

    # ---- R63: BODIES are land PLUS the unusable polar ocean rows ----------
    # The pole rows cannot be unknowns (|cos lat| <= COS_SAFE), but leaving
    # them at psi = 0 made them part of the gauge. As their own body they take
    # a free constant set by a circulation constraint, which is the standard
    # regularisation of the coordinate singularity.
    polar_hole = ocean & ~(np.abs(cosp) > COS_SAFE)[:, None]
    body = land | polar_hole
    lab, n = ndimage.label(body, structure=np.ones((3, 3)))
    for i in range(MR):
        a, bb = lab[i, 0], lab[i, -1]
        if a and bb and a != bb:
            lab[lab == bb] = a
    ids, counts = np.unique(lab[lab > 0], return_counts=True)
    GAUGE = int(lab[MR - 1, 0])        # the body containing the south pole
    cent = {k: LATm[np.where(lab == k)[0]].mean() for k in ids}
    # R63: NO landmass is pinned with the gauge any more. MIN_ISLAND_CELLS is
    # retained only as a reporting threshold.
    islands = [int(k) for k in ids if k != GAUGE]
    isl_index = {k: i for i, k in enumerate(islands)}
    n_sub = int(sum(1 for k, c in zip(ids, counts) if c < MIN_ISLAND_CELLS))
    NPOLE = int(lab[0, 0]) if polar_hole[0].any() else None
    print(f"{len(ids)} bodies ({n_sub} below the old {MIN_ISLAND_CELLS}-cell "
          f"floor, now FREE); gauge = body {GAUGE} (south pole); north polar "
          f"hole = body {NPOLE}; {len(islands)} island constants")

    land_frac = land.mean(axis=1)
    w_fd = 1.0 / (1.0 + (land_frac / K_FD) ** N_FD)
    R_B_eff = R_B * rb_scale                    # R51-4 (a) lever
    print(f"  friction   R_B = {R_B} x {rb_scale} = {R_B_eff:.3e}  [{tag}]")
    r_field = R_B_eff / H_m + R_EDDY + R_CHAN * w_fd[:, None]

    # ---- v7: the f/H operator ingredients (F05) ---------------------------
    TOPO = topo
    n_upw = 0
    # DIAGNOSTIC switch (R66-6): island-rule 1/H weighting independent of the
    # interior operator, to attribute the f/H ACC change to its source.
    IW = (TOPO == "fh") if island_weight == "auto" else (island_weight == "H")
    if TOPO == "fh" or IW:
        f_cor = 2 * OMEGA * np.sin(phi)
        He = np.minimum(H_m, hc) if hc else H_m.copy()
        m_oc = ocean.astype(float)
        sig_y = 100.0e3 / dy
        num = np.empty_like(He)
        den = np.empty_like(He)
        for i in range(MR):
            sx = min(100.0e3 / max(R_M * DLAM * max(abs(cosp[i]), COS_SAFE), 1.0), MC / 4)
            num[i] = ndimage.gaussian_filter1d(He[i] * m_oc[i], sx, mode="wrap")
            den[i] = ndimage.gaussian_filter1d(m_oc[i], sx, mode="wrap")
        num = ndimage.gaussian_filter1d(num, sig_y, axis=0, mode="nearest")
        den = ndimage.gaussian_filter1d(den, sig_y, axis=0, mode="nearest")
        He = np.where(den > 1e-6, num / np.maximum(den, 1e-12), float(He.max()))
        He = np.clip(He, H_MIN, H_MAX)
        if uniform_test:
            He = np.full_like(H_m, 4000.0)
        q = f_cor[:, None] / He
        qy = np.zeros_like(q)
        qy[1:-1] = (q[:-2] - q[2:]) / (2 * dy)          # north positive
        qy[0], qy[-1] = qy[1], qy[-2]
        dxr = (R_M * DLAM * np.maximum(np.abs(cosp), COS_SAFE))[:, None]
        qx = (np.roll(q, -1, 1) - np.roll(q, 1, 1)) / (2 * dxr)
        Hx = (np.roll(He, -1, 1) - np.roll(He, 1, 1)) / (2 * dxr)
        Hy = np.zeros_like(He)
        Hy[1:-1] = (He[:-2] - He[2:]) / (2 * dy)
        a_x = He * qy                   # multiplies psi_x  (uniform H: = beta)
        a_y = -He * qx                  # multiplies psi_y
        c_fr = r_field / He             # friction coefficient inside div()
        topo_rhs = -(Hx * tauy - Hy * taux) / (RHO_W * He)
        ratio = np.abs(a_x) / np.maximum(beta[:, None], 1e-30)
        print(f"  F05 f/H: H_c = {hc if hc else 'full depth'}"
              f"{' [UNIFORM 4000 m TEST]' if uniform_test else ''}; |a_x|/beta over "
              f"ocean p50 {np.median(ratio[usable]):.2f}, p90 "
              f"{np.percentile(ratio[usable], 90):.1f}, p99 {np.percentile(ratio[usable], 99):.1f}")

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
            if TOPO == "fh":
                H0 = He[i, j]
                for (ii, jj, d) in ((i, (j - 1) % MC, dx), (i, (j + 1) % MC, dx),
                                    (i - 1, j, dy), (i + 1, j, dy)):
                    if ii < 0 or ii >= MR:
                        continue
                    wet = usable[ii, jj]
                    # ONE LEVER: friction is v6's form exactly (r_ij on every
                    # face; H0 * r_ij/H0 = r_ij). The conservative face-averaged
                    # div((r/H) grad psi) is a SEPARATE change -- it adds the
                    # grad(r/H).grad(psi) term v6 omits and, at shelves where r
                    # jumps ~40x, it moved the ACC 177 -> 54 Sv in the uniform
                    # test. Declared omission, same as v6.
                    coef = H0 * c_fr[i, j] / d ** 2
                    diag -= coef
                    if wet:
                        add(k, idx[ii, jj], coef)
                    elif lab[ii, jj] in isl_index:
                        add(k, n_oc + isl_index[lab[ii, jj]], coef)
                # J term, hybrid centred/upwind: a_x psi_x + a_y psi_y
                for (aa, d, fwd, bwd) in ((a_x[i, j], dx, (i, (j + 1) % MC), (i, (j - 1) % MC)),
                                          (a_y[i, j], dy, (i - 1, j), (i + 1, j))):
                    if aa == 0.0:
                        continue
                    pe = abs(aa) * d / (2 * H0 * c_fr[i, j])
                    if pe <= 1.0:
                        terms = ((fwd, aa / (2 * d)), (bwd, -aa / (2 * d)))
                    else:
                        n_upw += 1
                        terms = (((fwd, aa / d), ((i, j), -aa / d)) if aa > 0
                                 else ((bwd, -aa / d), ((i, j), aa / d)))
                    for ((ii, jj), cc) in terms:
                        if ii < 0 or ii >= MR:
                            continue
                        if (ii, jj) == (i, j):
                            diag += cc
                        elif usable[ii, jj]:
                            add(k, idx[ii, jj], cc)
                        elif lab[ii, jj] in isl_index:
                            add(k, n_oc + isl_index[lab[ii, jj]], cc)
                add(k, k, diag)
                rhs[k] = curl[i, j] / RHO_W + topo_rhs[i, j]
                continue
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
    bnd = usable & ndimage.binary_dilation(body, np.ones((3, 3)))   # R63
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
                if IW:
                    c /= He[i, j]                    # v7: circulation of momentum/H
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
                wind += (-(taux[i, j] * di + tauy[i, j] * dj) * dl / RHO_W
                         / (He[i, j] if IW else 1.0))
        rhs[req] = wind

    A = sp.csr_matrix(sp.coo_matrix((vals, (rows, cols)), shape=(N, N)))
    if TOPO == "fh":
        print(f"  F05 hybrid differencing: {n_upw:,} upwinded J terms "
              f"({100 * n_upw / max(2 * n_oc, 1):.1f}% of 2 x {n_oc:,})")
    print(f"assembled in {time.time()-t0:.0f}s; solving ...", flush=True)
    v = spsolve(A.tocsc(), rhs)
    t_solve = time.time() - t0

    # ================= F01 DIAGNOSTICS (R62): a psi range is not a result ====
    finite = bool(np.all(np.isfinite(v)))
    resid = A @ v - rhs
    rel_resid = float(np.linalg.norm(resid) / max(np.linalg.norm(rhs), 1e-300))
    isl_rows = np.arange(n_oc, N)
    isl_resid = (float(np.max(np.abs(resid[isl_rows]))
                       / max(np.max(np.abs(rhs[isl_rows])), 1e-300))
                 if len(isl_rows) else 0.0)
    print(f"  solve: finite={finite}  relative residual {rel_resid:.2e}  "
          f"max island-row residual {isl_resid:.2e}")

    psi = np.zeros((MR, MC))
    psi[usable] = v[:n_oc]
    for kk in islands:
        psi[lab == kk] = v[n_oc + isl_index[kk]]
    lon_s = np.arange(MC) * 360.0 / MC

    # ---- ACC (R63). Two definitions, both physically defined:
    # (1) NET CIRCUMPOLAR TRANSPORT = psi(north polar body) - psi(gauge): the
    #     net eastward flow across ANY complete pole-to-pole meridian.
    # (2) the GATE: meridional sections from the south cap north to the first
    #     landmass, taken across 329-349 E where R47 located the southern
    #     corridor (~1,480 km near 339 E). The gate is the NARROWEST section.
    #     An earlier diagnostic took the minimum |transport| instead, which
    #     simply finds a longitude whose bounding body has psi near zero and
    #     reported an 8,307 km "channel" -- withdrawn.
    net_circ = (float(v[n_oc + isl_index[NPOLE]] / SV)
                if NPOLE in isl_index else 0.0)
    print(f"  NET CIRCUMPOLAR (pole-to-pole) transport: {net_circ:+.1f} Sv")

    def acc_section(c):
        col = lab[:, c]
        i = MR - 1
        while i >= 0 and col[i] == GAUGE:
            i -= 1
        if i < 0 or land[i, c]:
            return None
        i_s = i
        while i >= 0 and not land[i, c]:
            i -= 1
        if i < 0:
            return None
        k = int(lab[i, c])
        val = float(v[n_oc + isl_index[k]] / SV) if k in isl_index else 0.0
        return dict(lon=round(float(lon_s[c]), 2),
                    width_km=round((i_s - i) * dy / 1000.0, 0),
                    north_land_lat=round(float(LATm[i]), 2),
                    bounding_body=k, transport_Sv=round(val, 2))
    gate_cols = [c for c in range(MC) if 329.0 <= lon_s[c] <= 349.0]
    acc_secs = [x for x in (acc_section(c) for c in gate_cols) if x]
    acc_gate = min(acc_secs, key=lambda x: x["width_km"]) if acc_secs else None
    if acc_gate:
        print(f"  ACC gate (narrowest 329-349E): {acc_gate['transport_Sv']:+.1f} "
              f"Sv at {acc_gate['lon']:.1f}E, {acc_gate['width_km']:.0f} km wide")

    # ---- gyres: flow across a zonal ocean segment = delta-psi along it, so
    # max(psi) - min(psi) along each contiguous zonal ocean run is the
    # meridional (Sverdrup) transport that segment carries.
    def zonal_segments(i):
        row = ocean[i]
        if row.all():
            return [np.arange(MC)]
        start = int(np.argmin(row))           # begin on land so runs don't wrap
        order = (np.arange(MC) + start) % MC
        segs, cur = [], []
        for c in order:
            if row[c]:
                cur.append(c)
            elif cur:
                segs.append(np.array(cur)); cur = []
        if cur:
            segs.append(np.array(cur))
        return segs
    BANDS = {"N_subpolar": (45, 65), "N_subtropical": (15, 40),
             "S_subtropical": (-40, -15), "S_subpolar": (-65, -45)}
    gyres = {}
    for name, (la0, la1) in BANDS.items():
        rows = [i for i in range(MR) if la0 <= LATm[i] <= la1]
        best = []
        for i in rows:
            for seg in zonal_segments(i):
                if len(seg) < 8:
                    continue
                p = psi[i, seg]
                tr = float((p.max() - p.min()) / SV)
                best.append((tr, float(LATm[i]), float(lon_s[seg[0]]),
                             float(lon_s[seg[-1]]), frozenset(seg.tolist())))
        best.sort(reverse=True)
        # one entry per basin: drop segments whose longitude span overlaps a
        # stronger one already kept
        # R63: overlap tested on the actual column SETS, so segments that wrap
        # past 360 are de-duplicated too (v5 listed one gyre three times).
        kept = []
        for b in best:
            if all(not (b[4] & k[4]) for k in kept):
                kept.append(b)
            if len(kept) == 4:
                break
        gyres[name] = [dict(transport_Sv=round(t, 1), lat=round(la, 1),
                            lon_from=round(l0, 1), lon_to=round(l1, 1))
                       for t, la, l0, l1, _ in kept]
        print(f"  {name:14s} " + "  ".join(
            f"{g['transport_Sv']:.0f} Sv @{g['lat']:+.0f} ({g['lon_from']:.0f}-"
            f"{g['lon_to']:.0f}E)" for g in gyres[name]))

    out = {"producer": "c1_l4_ocean_repointed_v7.py", "date": str(date.today()),
           "variant": tag, "rb_scale": rb_scale,
           "v7": {"topo": TOPO, "H_c_m": hc, "uniform_test": uniform_test,
                  "freeze": str(FREEZE_PATH) if FREEZE_PATH else "default (loader FREEZE)",
                  "purpose": PURPOSE, "upwinded_J_terms": n_upw,
                  "island_weight_1_over_H": bool(IW)},
           "ported_from": "modeling/cearoi_model/scripts/l4_ocean_v20_islands.py",
           "grid": [MR, MC], "n_islands": len(islands), "n_unknowns": int(N),
           "solve_seconds": round(t_solve, 1),
           "constants": {"R_B": R_B, "R_B_effective": R_B * rb_scale,
                         "R_EDDY": R_EDDY, "R_CHAN": R_CHAN,
                         "K_FD": K_FD, "N_FD": N_FD},
           "inputs": {"bed": "bed v7 (R56)", "winds": "winds v3 (R58)",
                      "mask": "physics mask v1 (R61)",
                      "passages": "contracts APPLIED (R59)"},
           "mask": mask_note,
           "diagnostics": {"finite": finite, "relative_residual": rel_resid,
                           "max_island_row_residual": isl_resid},
           "net_circumpolar_Sv": net_circ, "acc_gate": acc_gate, "acc_sections": acc_secs,
           "bodies": {"total": int(len(ids)), "below_old_floor_now_free": n_sub,
                      "gauge": GAUGE, "north_polar_hole": NPOLE},
           "gyres_by_band": gyres,
           "psi_range_Sv": [round(float(psi[usable].min() / SV), 1),
                            round(float(psi[usable].max() / SV), 1)],
           "legacy_benchmark": "WITHDRAWN (R57-2) - ACC 210 / gyres 102,68,137 "
                               "may NOT be used to validate this result",
           "passages_applied": passage_log,
           "input_graph": CL.provenance(FREEZE_PATH),
           "schema": {"psi": "m3/s, barotropic transport streamfunction",
                      "psi_full": "alias of psi for l4_thermocline_v20",
                      "grid": f"{MR}x{MC} full sphere -90..+90",
                      "units": "SI", "producer_version": 7},
           "known_open": ["F05 no f/H topographic steering - cannot test the "
                          "ridge isobath mechanism",
                          "resolution sensitivity not yet run"],
           "fixed_in_v6": ["north polar hole was pinned psi=0 with the gauge, "
                           "forcing zero net circumpolar transport",
                           "sub-floor landmasses were pinned psi=0 with the "
                           "gauge"]}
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
                    help="actually solve (hold released at R62)")
    ap.add_argument("--rb-scale", type=float, default=1.0,
                    help="R51-4 (a) friction sensitivity: multiply R_B")
    ap.add_argument("--tag", default="base")
    ap.add_argument("--freeze", default=None)
    ap.add_argument("--purpose", default="solve", choices=["solve", "experiment"])
    ap.add_argument("--topo", default="flat", choices=["flat", "fh"])
    ap.add_argument("--hc", type=float, default=None,
                    help="f/H compensation depth cap, m (None = full depth)")
    ap.add_argument("--uniform-test", action="store_true",
                    help="fh operator with uniform 4000 m depth: must reproduce flat")
    ap.add_argument("--island-weight", default="auto", choices=["auto", "H", "none"],
                    help="DIAGNOSTIC: island rule 1/H weighting (auto = on iff fh)")
    a = ap.parse_args()
    main(a.run, a.rb_scale, a.tag, a.freeze, a.purpose, a.topo, a.hc, a.uniform_test,
         a.island_weight)
