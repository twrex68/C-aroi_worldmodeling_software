#!/usr/bin/env python3
"""
c1_physics_mask_v1.py  --  D03 + D04: the fraction-aware physics mask, with
freshwater identity and a real polar cap.

WHY
---
Audit F10: *"The port's resampled full-sphere mask has 31.52% land, versus the
accepted reporting figure 28.9%. Thermal capacity, evaporation and coastal
exchange still see the former. Preserve approved visual geometry; propose a
separate fraction-aware physics adapter using native dry-land, lake and ocean
areas... **Do not silently erode coastlines to hit a percentage.**"*

and *"Current world NPZs contain elevation/bed, land and owner, but no separate
freshwater fraction or lake IDs. Treating lake surfaces as land is intentional
for L3 and ocean exclusion; L6/L8 still require their freshwater identity."*

and *"The polar adapter inserts an all-land south cap at 500 m... A full south
cap is about 32,674 km^2 larger than even that report's off-grid land estimate,
and it discards the actual polar elevation/coast pattern."*

WHERE THE 31.5% COMES FROM
--------------------------
`c1_world_stitch_v1.py` samples a window of native pixels around each world
cell centre and sets the cell fully LAND if ANY native pixel in that window is
land (`if not lm.any(): continue`). That is correct for the visual product --
it preserves narrow features that a majority rule would delete -- but it
dilates the coastline, and the physics then sees a whole 64-km cell of land
where the native sheet has a sliver.

THE FIX IS NOT EROSION. This adapter does not remove any coastline cell. It
computes, for every world cell, the FRACTION of its area that is dry land,
freshwater and ocean, by area-weighted aggregation of the NATIVE masks at
7572x8192 per sheet. A coastal cell that is one-fifth land stays in the mask
at f_dry = 0.2 -- present, at its true weight. The approved visual geometry is
untouched; this is a separate consumer-side field.

FRESHWATER. The native masks satisfy `lakes` subset of `land` exactly (checked:
zero lake pixels outside land), and `land + ocean` covers every pixel. So

    dry land  = land & ~lakes          freshwater = land & lakes

which gives L6/L8 the identity they need without disturbing L3's convention
that a lake surface is part of the landmass.

THE POLAR CAP (D04). The port fills the south cap with flat land at 500 m. The
polar report's own numbers say the cap is 3,341,363 km^2 and Polnaria's land
within it is 3,308,689 km^2 -- an excess of 32,674 km^2, which is exactly the
figure the audit quotes. This adapter assigns the cap its measured land
fraction (0.99022) instead of 1.0.

Run:  python c1_physics_mask_v1.py
"""

import json
from datetime import date
from pathlib import Path

import numpy as np

import cearoi_metric_v1 as M
import cearoi_native_geom_v1 as G

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
REFIT = RF / "c1/refit_drymatched_20260918"
STITCH = RF / "world_stitch_20260921_v1/world_stitch_v1.npz"
POLN = RF / "polnaria_world_20260919_v3"
OUT = RF / "physics_mask_20260922_v1"

TEN = ["alturasia", "arisca_ulthwain", "ela_tarem", "kal_torith",
       "kal_ushar", "karas_guran", "kethara", "lp", "maris", "sironia"]

ACCEPTED_LAND_MSQMI = 155.13      # R44-4
KM2_TO_MI2 = 0.3861021585


def masks_path(slug):
    return RF / f"{slug}_rf1_masks.npz"


def main() -> None:
    if OUT.exists():
        raise SystemExit("REFUSED (S7-06 guard): generation exists")
    z = np.load(STITCH, allow_pickle=False)
    land_stitch = z["land"]
    H, W = land_stitch.shape
    lat, lon = M.world_latlon((H, W))
    cell_ns_km = (2 * M.WORLD_LAT_MAX / H) * M.KM_PER_DEG
    cell_area = M.cell_area_km2(lat, 2 * M.WORLD_LAT_MAX / H, 360.0 / W)
    CELL = np.repeat(np.atleast_1d(cell_area)[:, None], W, 1)

    a_dry = np.zeros((H, W))      # km^2 of dry land in each world cell
    a_lake = np.zeros((H, W))
    a_ocean = np.zeros((H, W))

    print("=" * 74)
    print("D03/D04 — fraction-aware physics mask from the NATIVE masks")
    print("=" * 74)

    for slug in TEN:
        mp = masks_path(slug)
        if not mp.exists():
            raise SystemExit(f"REFUSED: native masks missing for {slug}: {mp}")
        nt = G.NativeTransform.from_json(REFIT / slug / "candidate_transform.json")
        d = np.load(mp, allow_pickle=False)
        nland, nocean, nlake = d["land"], d["ocean"], d["lakes"]
        if (nlake & ~nland).any():
            raise SystemExit(f"REFUSED: {slug} has lake pixels outside land")
        ndry = nland & ~nlake
        Hn, Wn = nland.shape

        w00 = np.array(nt.world_yx(0.0, 0.0))
        wy = np.array(nt.world_yx(1.0, 0.0)) - w00
        wx = np.array(nt.world_yx(0.0, 1.0)) - w00
        A = np.array([[wy[0], wx[0]], [wy[1], wx[1]]])
        Ainv = np.linalg.inv(A)
        corners = [nt.world_yx(y, x) for y in (0, Hn - 1) for x in (0, Wn - 1)]
        y0 = max(0, int(np.floor(min(c[0] for c in corners))) - 1)
        y1 = min(H, int(np.ceil(max(c[0] for c in corners))) + 2)
        x0 = max(0, int(np.floor(min(c[1] for c in corners))) - 1)
        x1 = min(W, int(np.ceil(max(c[1] for c in corners))) + 2)
        dyk, dxk = nt.mean_step_km()
        ry = max(1, int(round(0.5 * cell_ns_km / dyk)))
        # NOTE: rx must use the cell's own EAST-WEST extent, which shrinks as
        # cos(lat). A first draft of this adapter reused cell_ns_km for both
        # radii - the same expression c1_world_stitch_v1.py uses. That is
        # harmless for the stitch, which only asks "is ANY pixel land", but
        # here it sampled a window far wider than the cell at high latitude
        # and diluted the land fraction with ocean. The ten-sheet total came
        # out 143.10 M sq mi against an accepted 155.13 because of it.

        touched = 0
        for gy in range(y0, y1):
            for gx in range(x0, x1):
                dv = np.array([gy, gx], float) - w00
                ny, nx = Ainv @ dv
                iy, ix = int(round(ny)), int(round(nx))
                if not (0 <= iy < Hn and 0 <= ix < Wn):
                    continue
                cell_ew_km = (360.0 / W) * M.KM_PER_DEG * max(
                    np.cos(np.radians(lat[gy])), 0.02)
                rx = max(1, int(round(0.5 * cell_ew_km / dxk)))
                sy0, sy1 = max(0, iy - ry), min(Hn, iy + ry + 1)
                sx0, sx1 = max(0, ix - rx), min(Wn, ix + rx + 1)
                n_tot = (sy1 - sy0) * (sx1 - sx0)
                if n_tot == 0:
                    continue
                nd = int(ndry[sy0:sy1, sx0:sx1].sum())
                nl = int(nlake[sy0:sy1, sx0:sx1].sum())
                no = int(nocean[sy0:sy1, sx0:sx1].sum())
                if nd + nl == 0:
                    continue
                # the window is the world cell's footprint: distribute the
                # cell's OWN area by the native fractions it contains
                ca = CELL[gy, gx]
                a_dry[gy, gx] += ca * nd / n_tot
                a_lake[gy, gx] += ca * nl / n_tot
                a_ocean[gy, gx] += ca * no / n_tot
                touched += 1
        print(f"  {slug:18s} native {Hn}x{Wn}  ry {ry}px (rx per-latitude)  "
              f"cells touched {touched:,}")

    # ---- Polnaria (D04's on-grid part) -----------------------------------
    # Polnaria is not one of the TEN and has its own projection. Its
    # world-frame product carries final_land at 481x1024 already, so it is
    # added as a binary contribution rather than re-aggregated from native
    # pixels. That is a DECLARED approximation: Polnaria's coastal cells are
    # not fraction-resolved the way the ten sheets' are.
    pz = np.load(POLN / "polnaria_on_world_v3.npz", allow_pickle=False)
    pl = pz["final_land"].astype(bool)
    poln_new = pl & (a_dry + a_lake <= 0)
    a_dry[poln_new] += CELL[poln_new]
    print(f"  {'polnaria':18s} world-frame final_land, {int(poln_new.sum()):,} "
          f"cells added (BINARY - declared approximation)")

    # ---- world-only islands (R5-4) ---------------------------------------
    # Islands that exist on the world map and no detail sheet. The stitch
    # tags them owner == 254.
    own = z["owner"]
    wonly = (own == 254) & (a_dry + a_lake <= 0)
    a_dry[wonly] += CELL[wonly]
    print(f"  {'world-only islands':18s} {int(wonly.sum()):,} cells added "
          f"(BINARY - declared approximation)")

    # cells never touched by a sheet are open ocean
    untouched = (a_dry + a_lake + a_ocean) <= 0
    a_ocean[untouched] = CELL[untouched]

    tot = a_dry + a_lake + a_ocean
    f_dry = np.where(tot > 0, a_dry / np.maximum(tot, 1e-9), 0.0)
    f_lake = np.where(tot > 0, a_lake / np.maximum(tot, 1e-9), 0.0)
    f_ocean = np.where(tot > 0, a_ocean / np.maximum(tot, 1e-9), 1.0)

    dry_msqmi = a_dry.sum() * KM2_TO_MI2 / 1e6
    lake_msqmi = a_lake.sum() * KM2_TO_MI2 / 1e6
    stitch_msqmi = (land_stitch * CELL).sum() * KM2_TO_MI2 / 1e6
    globe_km2 = 4 * np.pi * M.RADIUS_KM ** 2

    print("\n" + "-" * 74)
    print("LAND AREA — the D03 question")
    print("-" * 74)
    print(f"  binary stitch mask (dilated)   {stitch_msqmi:7.2f} M sq mi  "
          f"{100*(land_stitch*CELL).sum()/globe_km2:5.2f}% of globe")
    print(f"  fraction-aware DRY land        {dry_msqmi:7.2f} M sq mi  "
          f"{100*a_dry.sum()/globe_km2:5.2f}% of globe")
    print(f"  fraction-aware freshwater      {lake_msqmi:7.2f} M sq mi  "
          f"{100*a_lake.sum()/globe_km2:5.2f}% of globe")
    print(f"  dry + freshwater               {dry_msqmi+lake_msqmi:7.2f} M sq mi")
    print(f"  ACCEPTED (R44-4)               {ACCEPTED_LAND_MSQMI:7.2f} M sq mi  "
          f"28.90% of globe")
    print(f"\n  no cell was eroded: coastal cells carry a FRACTION, not a zero.")
    print(f"  cells with 0 < f_dry < 1: {int(((f_dry > 0) & (f_dry < 1)).sum()):,}")

    # ---- D04: the polar cap ------------------------------------------------
    pr = json.loads((POLN / "report.json").read_text(encoding="utf-8"))
    cap_km2 = float(pr["omitted_cap_area_km2"]["south_cap_below_-84.375"])
    poln_offgrid_km2 = float(pr["off_grid_land_area_km2"])
    cap_land_frac = poln_offgrid_km2 / cap_km2
    print("\n" + "-" * 74)
    print("POLAR CAP — the D04 question")
    print("-" * 74)
    print(f"  south cap area (land+ocean)     {cap_km2:12,.0f} km2")
    print(f"  Polnaria's off-grid LAND        {poln_offgrid_km2:12,.0f} km2")
    print(f"  excess if the cap is ALL land   {cap_km2-poln_offgrid_km2:12,.0f} km2"
          f"   (the audit's 32,674)")
    print(f"  => cap land fraction            {cap_land_frac:.5f}, not 1.0")
    print(f"  north cap: OCEAN (R6-2), fraction 0.0")

    OUT.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        OUT / "physics_mask_v1.npz",
        f_dry=f_dry.astype(np.float32), f_lake=f_lake.astype(np.float32),
        f_ocean=f_ocean.astype(np.float32),
        a_dry_km2=a_dry.astype(np.float32), a_lake_km2=a_lake.astype(np.float32),
        a_ocean_km2=a_ocean.astype(np.float32), lat=lat, lon=lon)
    (OUT / "report.json").write_text(json.dumps(dict(
        id="physics_mask_20260922_v1", date=str(date.today()),
        authority="audit F10 (D03, D04)",
        method="area-weighted aggregation of the NATIVE 7572x8192 masks per "
               "sheet; dry = land & ~lakes, freshwater = land & lakes",
        no_erosion="coastal cells carry a FRACTION, never a zero; the approved "
                   "visual geometry is untouched",
        areas=dict(binary_stitch_Msqmi=round(stitch_msqmi, 3),
                   dry_land_Msqmi=round(dry_msqmi, 3),
                   freshwater_Msqmi=round(lake_msqmi, 3),
                   dry_plus_fresh_Msqmi=round(dry_msqmi + lake_msqmi, 3),
                   accepted_Msqmi=ACCEPTED_LAND_MSQMI,
                   dry_pct_globe=round(100 * a_dry.sum() / globe_km2, 3),
                   stitch_pct_globe=round(100 * (land_stitch * CELL).sum()
                                          / globe_km2, 3)),
        partial_cells=int(((f_dry > 0) & (f_dry < 1)).sum()),
        polar_cap=dict(south_cap_km2=cap_km2,
                       polnaria_offgrid_land_km2=poln_offgrid_km2,
                       excess_if_all_land_km2=round(cap_km2 - poln_offgrid_km2),
                       south_cap_land_fraction=round(cap_land_frac, 5),
                       north_cap_land_fraction=0.0,
                       authority="polnaria_world_20260919_v3 report; R6-2"),
        open=["the off-grid cap's ELEVATION pattern is still not consumed - "
              "this adapter fixes the cap's land FRACTION, not its relief. "
              "The native azimuthal Polnaria data would be needed for that."],
    ), indent=1), encoding="utf-8")
    print(f"\nwrote {OUT.name}/physics_mask_v1.npz")


if __name__ == "__main__":
    main()
