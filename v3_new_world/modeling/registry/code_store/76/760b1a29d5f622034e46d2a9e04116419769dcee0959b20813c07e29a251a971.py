#!/usr/bin/env python3
"""
test_passages_v1.py  --  F02 fixture suite: passage contracts, at EVERY
consuming resolution.

The audit's requirement is not just "apply the contract" but *"Test at every
consuming resolution"*, because a 60-km throat behaves completely differently
on a 64-km raster and a 32-km one. These fixtures check that the contract
survives regridding: the same contract, applied on grids from the world frame
down to the solver's own, must produce the SAME effective cross-section.

Run:  python test_passages_v1.py
"""

import json
from pathlib import Path

import numpy as np
from scipy import ndimage

import cearoi_metric_v1 as M
import cearoi_passages_v1 as P

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
BED = RF / "bathymetry_20260922_v7"
CONTRACT_SRC = RF / "bathymetry_20260921_v2/report.json"


def grid_metrics(H, W, lat):
    ns_km = (2 * M.WORLD_LAT_MAX / H) * M.KM_PER_DEG
    ew_km = (360.0 / W) * M.KM_PER_DEG * np.cos(np.radians(lat))
    return ns_km, ew_km


def downsample(land, depth, fy, fx):
    """Coarsen by integer factors. A coarse cell is ocean if ANY constituent
    cell is ocean -- the conservative choice for a passage, since averaging a
    narrow strait against its walls would close it."""
    H, W = land.shape
    Hc, Wc = H // fy, W // fx
    lc = land[:Hc * fy, :Wc * fx].reshape(Hc, fy, Wc, fx)
    dc = depth[:Hc * fy, :Wc * fx].reshape(Hc, fy, Wc, fx)
    ocean_any = (~lc).any(axis=(1, 3))
    # mean depth over the OCEAN cells of the block
    wet = (~lc).astype(float)
    tot = (dc * wet).sum(axis=(1, 3))
    cnt = wet.sum(axis=(1, 3))
    dmean = np.where(cnt > 0, tot / np.maximum(cnt, 1), 0.0)
    return ~ocean_any, dmean


def run():
    print("=" * 74)
    print("F02: passage contracts at every consuming resolution")
    print("=" * 74)
    contracts = P.load_contracts(CONTRACT_SRC)
    print(f"contracts loaded: {[c['id'] for c in contracts]}")
    for c in contracts:
        print(f"  {c['id']}: sill {c['sill_depth_m']:.0f} m, width "
              f"{c['passable_width_km']:.0f} km -> contract cross-section "
              f"{P.contract_area_m2(c):,.0f} m^2")
        print(f"     authority: {c['authority']}")
        print(f"     rule: {c['rule']}")

    z = np.load(BED / "bathymetry_v7.npz", allow_pickle=False)
    land0, depth0 = z["land"], np.maximum(-z["z_bed"], 0.0)
    H0, W0 = land0.shape
    results = {}

    print("\n" + "-" * 74)
    print("RESOLUTION SWEEP — the contract must survive regridding")
    print("-" * 74)
    print(f"{'grid':>12}{'cell NS km':>12}{'raster width':>14}{'raster area':>15}"
          f"{'scale':>9}{'applied area':>15}")
    for fy, fx in ((1, 1), (2, 2), (3, 4)):
        land, depth = (land0, depth0) if (fy, fx) == (1, 1) else \
            downsample(land0, depth0, fy, fx)
        H, W = land.shape
        lat, lon = M.world_latlon((H, W))
        ns_km, ew_km = grid_metrics(H, W, lat)
        c = contracts[0]
        loc = P.locate(c, lat, lon, land, depth, ns_km, ew_km)
        depth_out, scale = P.apply_to_depth(c, loc, depth)
        eff = P.effective_area(loc, depth_out, ns_km, ew_km)
        results[f"{H}x{W}"] = dict(
            raster_width_km=round(loc["raster_width_km"], 1),
            raster_area_m2=round(loc["raster_area_m2"]),
            scale=round(scale, 4), effective_area_m2=round(eff),
            orientation=loc["orientation"], n_cells=len(loc["cells"]))
        print(f"{H}x{W:<7}{ns_km:>12.1f}{loc['raster_width_km']:>13.0f}km"
              f"{loc['raster_area_m2']:>15,.0f}{scale:>9.3f}{eff:>15,.0f}")

    target = P.contract_area_m2(contracts[0])
    effs = [v["effective_area_m2"] for v in results.values()]
    ok_match = all(abs(e - target) < 1e-6 * target for e in effs)
    print(f"\ncontract cross-section target        {target:>15,.0f} m^2")
    print(f"effective area at every resolution   "
          f"{'MATCHES' if ok_match else 'DIFFERS'}  {effs}")

    print("\n" + "-" * 74)
    print("WHAT THE CONTRACT ACTUALLY DOES TO MINITH")
    print("-" * 74)
    r0 = results[f"{H0}x{W0}"]
    print(f"  raster channel : {r0['n_cells']} cells, {r0['raster_width_km']:.0f} km "
          f"wide ({r0['orientation']} constriction)")
    print(f"  contract       : {contracts[0]['passable_width_km']:.0f} km wide, "
          f"{contracts[0]['sill_depth_m']:.0f} m sill")
    print(f"  raster area {r0['raster_area_m2']:,.0f} m^2  ->  contract "
          f"{target:,.0f} m^2   scale x{r0['scale']:.3f}")
    if r0["scale"] > 1:
        print("  => the contract OPENS Minith relative to the raster. The raster is")
        print("     4x too wide but 10x too shallow, and depth wins: the authored")
        print("     throat carries MORE exchange than the resolved cells, not less.")
    else:
        print("  => the contract RESTRICTS Minith relative to the raster.")

    print("\n" + "=" * 74)
    checks = {
        "contract_loaded": len(contracts) > 0,
        "cross_section_matches_at_all_resolutions": ok_match,
        "orientation_consistent": len({v["orientation"] for v in results.values()}) == 1,
    }
    for k, v in checks.items():
        print(f"  {'PASS' if v else 'FAIL'}  {k}")
    print("=" * 74)
    (BED / "passage_contracts_applied.json").write_text(
        json.dumps({"schema_version": P.SCHEMA_VERSION,
                    "contracts": contracts,
                    "target_area_m2": target,
                    "by_resolution": results,
                    "checks": checks}, indent=1), encoding="utf-8")
    print(f"wrote {BED.name}/passage_contracts_applied.json")
    return checks


if __name__ == "__main__":
    run()
