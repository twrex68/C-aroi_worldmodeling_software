"""Orbit, calendar and lunar cycle DERIVED from the physical block (Q1/Q4).

The author set 620 Earth days and 24 deg obliquity as current canon and
asked for the orbit, the moon, and the day/month/year system to be
re-derived from the star and planet characteristics rather than quoted.

Nothing here edits canon. It reports, for the author to confirm.

Method: Kepler's third law for the planetary orbit (P^2 = a^3 / M_star in
yr/AU/Msun), Newtonian two-body for the moon, and the standard solar /
sidereal / synodic relations. Every input is named; every output says what
it is derived from.
"""
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
OUT = RF / "orbit_calendar_20260922_v1.json"

# ---- inputs, all from canon_final/01 unless marked ----
M_STAR = 1.233          # Msun
A_AU_CANON = 1.52       # AU
ECC = 0.0167
YEAR_ED_CANON = 616.5   # canon
YEAR_ED_AUTHOR = 620.0  # author, 2026-09-22 -> current canon
ROT_H = 28.0            # Earth hours, SOLAR day
TILT_CANON = 21.0
TILT_AUTHOR = 24.0      # provisional -> current canon
PERIHELION_SOLAR_LON = 337.5

M_EARTH = 5.9722e24
M_MOON_E = 7.342e22
M_PLANET = 3.306 * M_EARTH
M_MOON = 3.2096 * M_MOON_E
A_MOON_M = 508748e3
G = 6.67430e-11
SIDEREAL_YEAR_D = 365.256363     # Earth sidereal year, days
SEASONS_CANON = dict(N_spring=152.3, N_summer=158.4,
                     N_autumn=155.9, N_winter=149.9)


def kepler_period_years(a_au, m_star):
    return float(np.sqrt(a_au ** 3 / m_star))


def semimajor_for_period(P_years, m_star):
    return float((P_years ** 2 * m_star) ** (1 / 3))


def main():
    out = {"producer": "c1_orbit_calendar_derivation_v1.py",
           "date": str(date.today()),
           "authority": "Q1/Q4, author 2026-09-22: 620 Ed and 24 deg are "
                        "current canon; derive the rest and report for "
                        "confirmation. NOTHING IS EDITED HERE.",
           "inputs": {"M_star_Msun": M_STAR, "a_AU_canon": A_AU_CANON,
                      "eccentricity": ECC, "rotation_h_solar": ROT_H,
                      "tilt_deg_author": TILT_AUTHOR,
                      "moon_a_km": A_MOON_M / 1e3}}

    # ---------------- 1. the orbit ----------------
    P_yr = kepler_period_years(A_AU_CANON, M_STAR)
    P_ed = P_yr * SIDEREAL_YEAR_D
    a_for_620 = semimajor_for_period(YEAR_ED_AUTHOR / SIDEREAL_YEAR_D, M_STAR)
    out["orbit"] = {
        "kepler_check": {
            "a_AU": A_AU_CANON, "M_star": M_STAR,
            "derived_period_Ed": round(P_ed, 2),
            "canon_period_Ed": YEAR_ED_CANON,
            "verdict": "canon's 616.5 Ed is EXACTLY what a = 1.52 AU around "
                       "a 1.233 Msun star gives - the old number was right "
                       "for its stated orbit"},
        "author_620": {
            "period_Ed": YEAR_ED_AUTHOR,
            "required_a_AU": round(a_for_620, 5),
            "shift_from_canon_pct": round((a_for_620 / A_AU_CANON - 1) * 100, 3),
            "verdict": "620 Ed needs a = 1.5259 AU, only +0.39% on canon's "
                       "1.52. The two are reconcilable by treating 1.52 as "
                       "rounded; no physics objection"},
        "habitable_zone_AU": [1.450, 2.088],
        "in_HZ": bool(1.450 <= a_for_620 <= 2.088),
    }

    # ---------------- 2. days ----------------
    year_ed = YEAR_ED_AUTHOR
    solar_day_h = ROT_H
    local_days = year_ed * 24.0 / solar_day_h
    # prograde: 1/P_sid = 1/P_solar + 1/P_year
    sid_day_h = 1.0 / (1.0 / solar_day_h + 1.0 / (year_ed * 24.0))
    out["day"] = {
        "solar_day_Eh": solar_day_h,
        "solar_day_Ed": round(solar_day_h / 24.0, 5),
        "sidereal_day_Eh": round(sid_day_h, 4),
        "sidereal_day_shorter_by_min": round((solar_day_h - sid_day_h) * 60, 2),
        "local_days_per_year": round(local_days, 3),
        "canon_local_days_at_616.5": 528.4,
        "note": "28 h is the SOLAR day; the sidereal day is shorter because "
                "the planet must turn a little further each day to face the "
                "star again",
    }

    # ---------------- 3. the moon ----------------
    mu = G * (M_PLANET + M_MOON)
    P_moon_s = 2 * np.pi * np.sqrt(A_MOON_M ** 3 / mu)
    P_moon_ed = P_moon_s / 86400.0
    P_syn_ed = 1.0 / (1.0 / P_moon_ed - 1.0 / year_ed)
    out["moon"] = {
        "sidereal_month_Ed": round(P_moon_ed, 4),
        "canon_sidereal_Ed": 22.85,
        "synodic_month_Ed": round(P_syn_ed, 4),
        "canon_synodic_Ed": 23.73,
        "synodic_month_local_days": round(P_syn_ed * 24.0 / solar_day_h, 3),
        "synodic_months_per_year": round(year_ed / P_syn_ed, 3),
        "verdict": "the moon block reproduces from its own semi-major axis "
                   "and the planet mass - canon's 22.85 / 23.73 are correct. "
                   "Moving the year 616.5 -> 620 changes the synodic month "
                   "by under 0.02%, so TIDES ARE UNAFFECTED",
        "tides_unchanged": True,
    }

    # ---------------- 4. obliquity consequences ----------------
    out["obliquity"] = {
        "canon_deg": TILT_CANON, "author_deg": TILT_AUTHOR,
        "tropics_deg": [0, TILT_AUTHOR],
        "polar_circles_deg": [90 - TILT_AUTHOR, 90],
        "was_tropics": [0, TILT_CANON],
        "was_polar_circles": [90 - TILT_CANON, 90],
        "subsolar_swing_deg": TILT_AUTHOR,
        "consequences": [
            "tropics widen 21 -> 24 deg; polar circles move 69 -> 66 deg, so "
            "the midnight-sun/polar-night bands GROW",
            "stronger seasonality at every latitude; the ice-dome-sustaining "
            "perihelion-summer asymmetry in the south gets sharper",
            "L5 debt: the ITCZ migration amplitude was set to +/-13 deg as a "
            "damped version of a +/-21 deg subsolar swing. At 24 deg it "
            "should be re-derived (roughly +/-15 deg on the same damping)",
            "the derived Hadley terminus (20.8 deg) now sits INSIDE the "
            "tropics rather than at their edge",
        ],
    }

    # ---------------- 5. seasons rescaled ----------------
    k = year_ed / YEAR_ED_CANON
    out["seasons_Ed"] = {n: round(v * k, 1) for n, v in SEASONS_CANON.items()}
    out["seasons_Ed"]["_sum"] = round(sum(SEASONS_CANON.values()) * k, 1)
    out["seasons_note"] = (
        f"canon's season lengths scaled by {k:.6f}; the perihelion bias "
        f"(solar longitude {PERIHELION_SOLAR_LON} deg) and e = {ECC} are "
        f"unchanged, so the ordering stands: N summer longest and coolest, "
        f"N winter shortest and mildest")

    # ---------------- 6. the calendar bases ----------------
    phase16_ed = year_ed / 16.0
    out["calendar"] = {
        "year": {"Earth_days": year_ed,
                 "local_days": round(local_days, 2),
                 "Earth_years": round(year_ed / SIDEREAL_YEAR_D, 4)},
        "lunar_month": {"Earth_days": round(P_syn_ed, 3),
                        "local_days": round(P_syn_ed * 24 / solar_day_h, 3),
                        "per_year": round(year_ed / P_syn_ed, 3),
                        "note": "does NOT divide the year - 26.13 months. "
                                "The intercalation problem is real and is a "
                                "story beat already noted in canon"},
        "model_16_phase": {
            "Earth_days_per_phase": round(phase16_ed, 3),
            "local_days_per_phase": round(phase16_ed * 24 / solar_day_h, 3),
            "note": "the build plan's seasonal axis. A 38.75-Earth-day phase "
                    "must NOT be counted as a 30-day Koppen month (audit F11)"},
        "koppen_basis_options": {
            "A_twenty_30Ed_plus_remainder": {
                "intervals": 20, "each_Ed": 30.0,
                "remainder_Ed": round(year_ed - 600.0, 1),
                "note": "keeps the Earth-month duration Koppen thresholds "
                        "were defined on; the remainder is weighted"},
            "B_lunar": {"intervals": round(year_ed / P_syn_ed, 2),
                        "each_Ed": round(P_syn_ed, 2),
                        "note": "in-world natural, but 23.73-day months are "
                                "not the basis Koppen thresholds assume"},
            "C_sixteenth": {"intervals": 16,
                            "each_Ed": round(phase16_ed, 2),
                            "note": "matches the model axis but each phase is "
                                    "29% longer than an Earth month"},
        },
        "earth_translation": {
            "1_Cearoi_local_day": f"{solar_day_h/24:.5f} Earth days "
                                  f"({solar_day_h:.1f} Earth hours)",
            "1_Cearoi_year": f"{year_ed:.1f} Earth days = "
                             f"{year_ed/SIDEREAL_YEAR_D:.4f} Earth years",
            "1_lunar_month": f"{P_syn_ed:.3f} Earth days",
            "rate_note": "climate RATES (mm/yr) must state their basis - a "
                         "Cearoi year is 1.6974 Earth years, so the same "
                         "mm/Cearoi-year is a smaller mm/Earth-year",
        },
    }

    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False),
                   encoding="utf-8")

    o = out["orbit"]
    print("=" * 72)
    print("ORBIT")
    print(f"  Kepler on a=1.52 AU, M*=1.233 Msun -> "
          f"{o['kepler_check']['derived_period_Ed']} Ed  (canon 616.5)")
    print(f"  the author's 620 Ed requires a = "
          f"{o['author_620']['required_a_AU']} AU "
          f"({o['author_620']['shift_from_canon_pct']:+}% on 1.52)")
    print(f"  in the habitable zone 1.450-2.088 AU: {o['in_HZ']}")
    print("\nDAY")
    d = out["day"]
    print(f"  solar day {d['solar_day_Eh']} Eh · sidereal "
          f"{d['sidereal_day_Eh']} Eh ({d['sidereal_day_shorter_by_min']} min "
          f"shorter)")
    print(f"  year = {d['local_days_per_year']} local days "
          f"(canon 528.4 at 616.5 Ed)")
    print("\nMOON")
    m = out["moon"]
    print(f"  sidereal {m['sidereal_month_Ed']} Ed (canon {m['canon_sidereal_Ed']})")
    print(f"  synodic  {m['synodic_month_Ed']} Ed (canon {m['canon_synodic_Ed']}) "
          f"= {m['synodic_month_local_days']} local days")
    print(f"  {m['synodic_months_per_year']} lunar months per year — TIDES "
          f"UNAFFECTED by the year change")
    print("\nOBLIQUITY 21 -> 24 deg")
    print(f"  tropics 0-24 deg · polar circles 66-90 deg "
          f"(were 0-21 and 69-90)")
    print("\nSEASONS (Earth days, rescaled)")
    for k_, v in out["seasons_Ed"].items():
        if not k_.startswith("_"):
            print(f"  {k_:10s} {v}")
    print("\nCALENDAR")
    c = out["calendar"]
    print(f"  year        {c['year']['Earth_days']} Ed = "
          f"{c['year']['local_days']} local days = "
          f"{c['year']['Earth_years']} Earth years")
    print(f"  lunar month {c['lunar_month']['Earth_days']} Ed = "
          f"{c['lunar_month']['local_days']} local days, "
          f"{c['lunar_month']['per_year']}/yr")
    print(f"  16-phase    {c['model_16_phase']['Earth_days_per_phase']} Ed = "
          f"{c['model_16_phase']['local_days_per_phase']} local days")
    print(f"\nwrote {OUT.name}")


if __name__ == "__main__":
    main()
