#!/usr/bin/env python3
"""
c1_polar_bands_v1.py  --  D05: re-derive the midnight-sun and polar-night
band starts at the R51 obliquity of 24 degrees.

WHY THIS EXISTS
---------------
R51-1 changed the obliquity 21 -> 24 deg and flagged, rather than silently
rescaled, the two refraction-corrected band latitudes that canon carries:

    midnight-sun band starts  67.9 deg   (21-deg-derived)
    polar night starts        70.1 deg   (21-deg-derived)

Both are CONFIGURATION-derived under master prompt 3b -- they depend on
obliquity, atmospheric refraction and the solar semidiameter, none of which
the redraw touched.  They are therefore re-derivable exactly, with no
dependence on the map.

METHOD
------
The sun's centre sits h0 below the geometric horizon at apparent rise/set:

    h0 = -(refraction + semidiameter) = -(54.5' + 11.8') = -1.1050 deg

canon_final/01 rounds this to -1.106 deg; both are carried below so the
reproduction against the old 21-deg figures can be checked exactly.

Altitude at lower culmination (hour angle 180):
    sin a_min = sin(phi) sin(dec) - cos(phi) cos(dec) = -cos(phi + dec)
Altitude at upper culmination (hour angle 0):
    sin a_max = cos(phi - dec)

Midnight sun  <=>  a_min >= h0  at summer solstice (dec = +eps)
    phi >= 90 + h0 - eps
Polar night   <=>  a_max <= h0  at winter solstice (dec = -eps)
    phi >= 90 - h0 - eps

Both band starts therefore move EQUATORWARD by exactly the change in
obliquity, and the ring between them keeps a width of 2*|h0| set by
refraction alone.

Durations are integrated on the real orbit (e = 0.0167, perihelion at solar
longitude 337.5 deg) rather than assumed symmetric, so the northern and
southern figures differ as canon's perihelion placement intends.

Run:  python c1_polar_bands_v1.py
"""

import json
import math
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

# ---------------------------------------------------------------- constants
# All configuration-derived.  Sources named per master prompt 3c.
EPS_OLD_DEG = 21.0          # superseded obliquity (pre-R51)
EPS_NEW_DEG = 24.0          # R51-1
REFRACTION_ARCMIN = 54.5    # canon_final/01: dense 1.15 atm, 6.87 km scale height
SEMIDIAMETER_ARCMIN = 11.8  # canon_final/01: Anas at 1.526 AU subtends 0.395 deg
H0_CANON_DEG = -1.106       # the rounded value canon prints

YEAR_ED = 620.0             # R51-1
ECC = 0.0167                # canon_final/01, Earth's value by design
PERIHELION_SOLAR_LON_DEG = 337.5   # canon_final/01, biased to N winter solstice

OUT = Path(__file__).resolve().parents[1] / "intermediates" / "rf1" / "polar_bands_20260922_v1"


def h0_derived_deg() -> float:
    """Sun-centre depression at apparent rise/set, from its two components."""
    return -(REFRACTION_ARCMIN + SEMIDIAMETER_ARCMIN) / 60.0


def midnight_sun_start(eps_deg: float, h0_deg: float) -> float:
    """Lowest latitude at which the sun never sets at summer solstice."""
    return 90.0 + h0_deg - eps_deg


def polar_night_start(eps_deg: float, h0_deg: float) -> float:
    """Lowest latitude at which the sun never rises at winter solstice."""
    return 90.0 - h0_deg - eps_deg


def cap_fraction_of_globe(phi_deg: float) -> float:
    """Fraction of the WHOLE globe poleward of +/-phi (both caps together)."""
    return 1.0 - math.sin(math.radians(abs(phi_deg)))


# ------------------------------------------------------- orbit -> declination
def solar_longitude_series(n: int = 200_000):
    """
    Solar ecliptic longitude at equal time steps through one orbit.

    Kepler's equation solved by Newton iteration; true anomaly from the
    eccentric anomaly; solar longitude = true anomaly + longitude of
    perihelion, so that lambda = 0 is the northern vernal equinox.
    """
    t = np.linspace(0.0, 1.0, n, endpoint=False)          # fraction of the year
    M = 2.0 * np.pi * t                                    # mean anomaly
    E = M.copy()
    for _ in range(60):                                    # ample for e = 0.0167
        E = E - (E - ECC * np.sin(E) - M) / (1.0 - ECC * np.cos(E))
    nu = 2.0 * np.arctan2(
        np.sqrt(1.0 + ECC) * np.sin(E / 2.0),
        np.sqrt(1.0 - ECC) * np.cos(E / 2.0),
    )
    lam = nu + math.radians(PERIHELION_SOLAR_LON_DEG)
    return t, np.mod(lam, 2.0 * np.pi)


def declination_series(eps_deg: float, lam: np.ndarray) -> np.ndarray:
    return np.arcsin(math.sin(math.radians(eps_deg)) * np.sin(lam))


def durations_ed(phi_deg: float, eps_deg: float, h0_deg: float, t, dec) -> dict:
    """Days per year of continuous sun and of continuous night at latitude phi."""
    phi = math.radians(phi_deg)
    h0 = math.radians(h0_deg)
    a_min = np.arcsin(np.clip(-np.cos(phi + dec), -1.0, 1.0))
    a_max = np.arcsin(np.clip(np.cos(phi - dec), -1.0, 1.0))
    step = YEAR_ED / len(t)
    return {
        "midnight_sun_Ed": float(np.count_nonzero(a_min >= h0) * step),
        "polar_night_Ed": float(np.count_nonzero(a_max <= h0) * step),
    }


def main() -> None:
    h0d = h0_derived_deg()
    rows = []
    for label, h0 in (("derived", h0d), ("canon_rounded", H0_CANON_DEG)):
        for eps_label, eps in (("21_superseded", EPS_OLD_DEG), ("24_R51", EPS_NEW_DEG)):
            rows.append({
                "h0_basis": label,
                "h0_deg": round(h0, 4),
                "obliquity_deg": eps,
                "obliquity_label": eps_label,
                "midnight_sun_start_deg": round(midnight_sun_start(eps, h0), 3),
                "polar_night_start_deg": round(polar_night_start(eps, h0), 3),
                "ring_width_deg": round(2.0 * abs(h0), 3),
            })

    print("=" * 74)
    print("D05  --  midnight-sun and polar-night band starts")
    print("=" * 74)
    print(f"refraction {REFRACTION_ARCMIN}' + semidiameter {SEMIDIAMETER_ARCMIN}'"
          f"  ->  h0 = {h0d:.4f} deg   (canon prints {H0_CANON_DEG})")
    print()
    print(f"{'h0 basis':<14} {'obliquity':<16} {'midnight sun':>13} {'polar night':>13} {'ring':>7}")
    for r in rows:
        print(f"{r['h0_basis']:<14} {r['obliquity_label']:<16} "
              f"{r['midnight_sun_start_deg']:>12.3f}° {r['polar_night_start_deg']:>12.3f}° "
              f"{r['ring_width_deg']:>6.3f}°")

    # --- reproduction check against the superseded canon figures --------------
    ms21 = midnight_sun_start(EPS_OLD_DEG, H0_CANON_DEG)
    pn21 = polar_night_start(EPS_OLD_DEG, H0_CANON_DEG)
    ok = abs(ms21 - 67.9) < 0.05 and abs(pn21 - 70.1) < 0.05
    print(f"\nREPRODUCTION at 21 deg: {ms21:.3f} / {pn21:.3f} "
          f"vs canon 67.9 / 70.1  ->  {'MATCH' if ok else 'MISMATCH'}")
    if not ok:
        raise SystemExit("band formula does not reproduce the superseded figures")

    ms24 = midnight_sun_start(EPS_NEW_DEG, H0_CANON_DEG)
    pn24 = polar_night_start(EPS_NEW_DEG, H0_CANON_DEG)

    # --- area consequences ----------------------------------------------------
    print("\n" + "-" * 74)
    print("AREA (fraction of the whole globe, both hemispheres together)")
    print("-" * 74)
    area = {}
    for name, old, new in (("midnight sun", ms21, ms24), ("polar night", pn21, pn24)):
        fo, fn = cap_fraction_of_globe(old), cap_fraction_of_globe(new)
        area[name] = {"old_frac": fo, "new_frac": fn, "rel_growth": fn / fo - 1.0}
        print(f"  {name:<14} {old:.3f}° -> {new:.3f}°   "
              f"{100*fo:.3f}% -> {100*fn:.3f}% of globe   ({100*(fn/fo-1):+.1f}% relative)")

    # --- durations on the real orbit -----------------------------------------
    print("\n" + "-" * 74)
    print(f"DURATION at 24 deg, integrated on the real orbit "
          f"(e={ECC}, perihelion at solar lon {PERIHELION_SOLAR_LON_DEG}°)")
    print("-" * 74)
    t, lam = solar_longitude_series()
    dec = declination_series(EPS_NEW_DEG, lam)
    lat_rows = []
    for phi in (64.894, 67.106, 70.0, 75.0, 80.0, 85.0, 90.0,
                -64.894, -67.106, -70.0, -75.0, -80.0, -85.0, -90.0):
        d = durations_ed(phi, EPS_NEW_DEG, H0_CANON_DEG, t, dec)
        lat_rows.append({"lat_deg": phi, **d})
    print(f"{'lat':>9} {'midnight sun':>16} {'polar night':>16}")
    for r in lat_rows:
        print(f"{r['lat_deg']:>8.3f}° {r['midnight_sun_Ed']:>13.1f} Ed "
              f"{r['polar_night_Ed']:>13.1f} Ed")
    print("\nN/S asymmetry is the perihelion placement, not a bug: canon puts "
          "perihelion\nat solar longitude 337.5° precisely to give the north the "
          "milder regime.")

    # --- write ----------------------------------------------------------------
    OUT.mkdir(parents=True, exist_ok=True)
    payload = {
        "id": "polar_bands_20260922_v1",
        "debt_id": "D05",
        "authority": "R51-1 (obliquity 24 deg); master prompt 3b "
                     "(configuration-derived, survives the redraw)",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "inputs": {
            "refraction_arcmin": REFRACTION_ARCMIN,
            "semidiameter_arcmin": SEMIDIAMETER_ARCMIN,
            "h0_derived_deg": h0d,
            "h0_canon_deg": H0_CANON_DEG,
            "year_Ed": YEAR_ED,
            "eccentricity": ECC,
            "perihelion_solar_lon_deg": PERIHELION_SOLAR_LON_DEG,
        },
        "band_starts": rows,
        "superseded_canon": {"midnight_sun_start_deg": 67.9,
                             "polar_night_start_deg": 70.1,
                             "obliquity_deg": 21.0},
        "adopted_at_24deg": {"midnight_sun_start_deg": round(ms24, 3),
                             "polar_night_start_deg": round(pn24, 3),
                             "ring_width_deg": round(2 * abs(H0_CANON_DEG), 3)},
        "area_fractions": area,
        "durations_Ed": lat_rows,
        "reproduction_check": {"at_21deg": [round(ms21, 3), round(pn21, 3)],
                               "canon_prints": [67.9, 70.1], "match": ok},
    }
    (OUT / "report.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\nwrote {OUT / 'report.json'}")


if __name__ == "__main__":
    main()
