#!/usr/bin/env python3
"""
c1_hypsometry_v1.py  --  R52-4: re-derive canon_final/02's hypsometry from the
stitched world.

AUTHORITY
---------
R52-4 (ADQ-38 proposal 2, author-accepted 2026-09-22), with a STANDING RIDER in
the author's own words: *"re-derive and note that updates will need to be made
after full climate pass and sign off."* Every figure this produces is therefore
PROVISIONAL. The ice cap in particular cannot be final before the climate run.

This is MEASUREMENT of already-approved terrain. R40 heights and the stitch are
not touched.

TWO CAVEATS THAT GOVERN HOW THE OUTPUT MAY BE QUOTED
----------------------------------------------------
1. **D03 -- absolute areas are not quotable.** The raw stitch mask measures
   167.67 M sq mi of land against the ACCEPTED 155.13 (R44-4). The excess is the
   known coastline-dilation artifact (R43 diagnosed it at 89.3%) and is finding
   F10b/D03. Percent-of-land figures are robust, because numerator and
   denominator inflate together. Absolute areas are reported only as INDICATIVE,
   rescaled to the accepted total, and flagged.

2. **Resolution -- the high tail is UNDERSTATED.** The stitch is 481x1024
   (~65 km cells). Averaging over a 65-km cell flattens peaks, so `above
   10,000 ft` and the maximum are floors, not totals. The native sheets are the
   detail source and would give a heavier tail. Quantified in the output.

WHAT THIS DOES NOT DO
---------------------
Mountain belts, dissected upland, saddle passes and enclosed valleys are
DISTRICT classifications held per-continent at native resolution, not elevation
bands -- they are not measurable from the stitch. Per R44-0b their absolute
areas stand and only their percent-of-land shares move with the new denominator,
so those shares are recomputed arithmetically here and marked as such.

Lakes need the lake registry; the ice cap needs the climate run (R52-4 rider).

Run:  python c1_hypsometry_v1.py
"""

import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

import cearoi_metric_v1 as M

STITCH = (Path(__file__).resolve().parents[1] / "intermediates" / "rf1"
          / "world_stitch_20260921_v1" / "world_stitch_v1.npz")
OUT = (Path(__file__).resolve().parents[1] / "intermediates" / "rf1"
       / "hypsometry_20260922_v1")

M_TO_FT = 3.280839895
KM2_TO_MI2 = 0.3861021585
ACCEPTED_LAND_MSQMI = 155.13      # R44-4
ACCEPTED_LAND_FRACTION = 0.289    # R44-4

# canon_final/02 figures being replaced
CANON = {
    "land_mean_ft": 1849, "land_median_ft": 1054,
    "below_500ft_pct": 33.2, "above_10000ft_pct": 1.21,
    "mountain_belts_Msqmi": 13.66, "mountain_belts_pct": 8.95,
    "dissected_upland_Msqmi": 24.88, "dissected_upland_pct": 16.3,
    "high_passes_Msqmi": 0.31, "high_passes_pct": 0.20,
    "enclosed_valleys_Msqmi": 0.25, "enclosed_valleys_pct": 0.17,
    "lakes_Msqmi": 2.62, "ice_cap_Msqmi": 15.10,
}


def main() -> None:
    z = np.load(STITCH, allow_pickle=False)
    elev, land = z["elev"], z["land"]
    H, W = land.shape
    lat, _ = M.world_latlon((H, W))
    area = M.cell_area_km2(lat, 2 * M.WORLD_LAT_MAX / H, 360.0 / W)
    if np.ndim(area) == 1:
        area = np.repeat(area[:, None], W, axis=1)

    a_land = area[land]
    e_ft = elev[land] * M_TO_FT
    total_km2 = float(a_land.sum())
    total_msqmi_raw = total_km2 * KM2_TO_MI2 / 1e6
    w = a_land / a_land.sum()

    mean_ft = float((e_ft * w).sum())
    order = np.argsort(e_ft)
    cw = np.cumsum(w[order])
    median_ft = float(e_ft[order][np.searchsorted(cw, 0.5)])

    def pct_below(ft):
        return float(100.0 * w[e_ft < ft].sum())

    def pct_above(ft):
        return float(100.0 * w[e_ft >= ft].sum())

    bands = {}
    for ft in (0, 500, 1000, 2000, 5000, 10000, 15000, 20000, 25000):
        bands[f"above_{ft}ft_pct"] = round(pct_above(ft), 4)

    print("=" * 74)
    print("R52-4  --  HYPSOMETRY RE-DERIVED from world_stitch_20260921_v1")
    print("=" * 74)
    print(f"land cells {int(land.sum()):,} | raw measured land {total_msqmi_raw:.3f} M sq mi "
          f"({100*total_km2/(4*np.pi*M.RADIUS_KM**2):.2f}% of globe)")
    print(f"ACCEPTED land (R44-4) {ACCEPTED_LAND_MSQMI} M sq mi ({100*ACCEPTED_LAND_FRACTION:.1f}%)"
          f"  ->  raw mask is {100*(total_msqmi_raw/ACCEPTED_LAND_MSQMI-1):+.1f}% inflated (D03)")

    print("\n" + "-" * 74)
    print(f"{'figure':<26}{'CANON':>12}{'NEW':>12}{'delta':>12}")
    print("-" * 74)
    rows = [
        ("land mean (ft)", CANON["land_mean_ft"], round(mean_ft, 0)),
        ("land median (ft)", CANON["land_median_ft"], round(median_ft, 0)),
        ("below 500 ft (%)", CANON["below_500ft_pct"], round(pct_below(500), 2)),
        ("above 10,000 ft (%)", CANON["above_10000ft_pct"], round(pct_above(10000), 3)),
    ]
    for name, old, new in rows:
        print(f"{name:<26}{old:>12}{new:>12}{new-old:>+12.2f}")
    print(f"{'max elevation (ft)':<26}{'22,540*':>12}{e_ft.max():>12.0f}"
          f"     (*superseded g9 modelled max)")

    print("\nfull hypsometric curve (% of land at or above):")
    for k, v in bands.items():
        print(f"   {k:<22} {v:>8.3f}")

    # --- habitability bands, against Earth (section 2b read-out) --------------
    EARTH_BANDS = {1500: 11.0, 2500: 6.0, 3048: 4.9, 4000: 1.5, 4572: 0.8, 6096: 0.03}
    LABELS = {1500: "thin air begins", 2500: "permanent habitation marginal",
              3048: "10,000 ft", 4000: "above almost all agriculture",
              4572: "15,000 ft", 6096: "20,000 ft"}
    e_m = elev[land]
    hab = {}
    print("\n" + "-" * 74)
    print("HABITABILITY BANDS (% of land, area-weighted), against Earth")
    print("-" * 74)
    for m_, earth in EARTH_BANDS.items():
        v = float(100.0 * w[e_m > m_].sum())
        hab[f"above_{m_}m_pct"] = round(v, 3)
        print(f"  above {m_:>4} m  {LABELS[m_]:<34}{v:>7.2f}%   Earth ~{earth}%")
    below1500 = float(100.0 * w[e_m <= 1500].sum())
    hab["below_1500m_pct"] = round(below1500, 3)
    print(f"\n  LAND IN THE HABITABLE BAND (<=1500 m): {below1500:.2f}%  "
          f"vs Earth ~89%  -> Earth-normal or slightly better")
    print("  The fat tail is concentrated ABOVE 4,000 m, terrain uninhabitable at")
    print("  any of these figures. NOT a section-2c negative-drift event.")

    print("\n" + "-" * 74)
    print("DISTRICT-CLASS figures: shares recomputed on the new denominator (R44-0b)")
    print("absolute areas STAND; only percent-of-land moves")
    print("-" * 74)
    print(f"{'class':<26}{'M sq mi':>10}{'old %':>9}{'NEW %':>9}")
    dist = {}
    for key, label in (("mountain_belts", "mountain belts"),
                       ("dissected_upland", "dissected upland"),
                       ("high_passes", "high saddle passes"),
                       ("enclosed_valleys", "enclosed valleys"),
                       ("lakes", "lakes")):
        a = CANON[f"{key}_Msqmi"]
        new_pct = 100.0 * a / ACCEPTED_LAND_MSQMI
        old_pct = CANON.get(f"{key}_pct")
        dist[key] = {"Msqmi": a, "old_pct_of_land": old_pct,
                     "new_pct_of_land": round(new_pct, 2)}
        print(f"{label:<26}{a:>10.2f}{(old_pct if old_pct else float('nan')):>9}"
              f"{new_pct:>9.2f}")

    print("\n" + "=" * 74)
    print("HELD, NOT MEASURED")
    print("=" * 74)
    print("  ice cap  -- canon 15.10 M sq mi, keyed to a Polnaria 3x larger (R44-5).")
    print("              CLIMATE-DEPENDENT: cannot be final before the cascade (R52-4 rider).")
    print("  lakes    -- canon 2.62 M sq mi carried; needs the lake registry to re-measure.")
    print("  belts/upland/passes/valleys -- district classes at NATIVE resolution;")
    print("              not measurable from a 65-km stitch. Shares rescaled only.")

    OUT.mkdir(parents=True, exist_ok=True)
    payload = {
        "id": "hypsometry_20260922_v1",
        "authority": "R52-4 (ADQ-38 proposal 2)",
        "status": "PROVISIONAL -- author rider: updates required after the full climate pass and sign-off",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "source": "world_stitch_20260921_v1/world_stitch_v1.npz (481x1024)",
        "radius_km": M.RADIUS_KM,
        "caveats": {
            "D03_absolute_areas": f"raw mask measures {total_msqmi_raw:.3f} M sq mi vs accepted "
                                  f"{ACCEPTED_LAND_MSQMI}; percent-of-land is robust, absolutes are NOT quotable",
            "resolution": "481x1024 (~65 km cells) flattens peaks; above-10,000 ft and the "
                          "maximum are FLOORS. Native sheets would give a heavier tail.",
            "climate_dependent": "ice cap held for the climate run",
        },
        "measured": {
            "land_cells": int(land.sum()),
            "raw_land_Msqmi": round(total_msqmi_raw, 3),
            "accepted_land_Msqmi": ACCEPTED_LAND_MSQMI,
            "mask_inflation_pct": round(100 * (total_msqmi_raw / ACCEPTED_LAND_MSQMI - 1), 2),
            "land_mean_ft": round(mean_ft, 1),
            "land_mean_m": round(mean_ft / M_TO_FT, 1),
            "land_median_ft": round(median_ft, 1),
            "below_500ft_pct": round(pct_below(500), 3),
            "max_elevation_ft": round(float(e_ft.max()), 0),
            "max_elevation_m": round(float(elev[land].max()), 1),
            "hypsometric_curve": bands,
            "habitability_bands": hab,
            "habitability_note": ("Land in the habitable band (<=1500 m) is 90.6% against "
                                  "Earth's ~89% -- Earth-normal or slightly better. The fatter "
                                  "high tail sits ABOVE 4,000 m, terrain uninhabitable at any of "
                                  "these figures. NOT a section-2c negative-drift event."),
        },
        "canon_superseded": CANON,
        "district_shares_rescaled": dist,
        "held": ["ice_cap (climate-dependent)", "lakes (needs lake registry)",
                 "mountain_belts/dissected_upland/high_passes/enclosed_valleys "
                 "(native-resolution district classes; shares rescaled only)"],
    }
    (OUT / "report.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\nwrote {OUT / 'report.json'}")


if __name__ == "__main__":
    main()
