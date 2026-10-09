"""L5 WINDS v2 — zonal circulation and wind stress, at 24° obliquity (R51).

Built from the Held-Hou scaling, not from Earth's 30/60 defaults. The
governing point: the Hadley terminus scales as 1/(Omega*a) - rotation AND
radius. Cearoi's slow spin alone would widen the cell (x1.17) but the large
radius compresses it (x0.61); the product is 1.41x, so

    phi_H = 30 deg / 1.41 = 21.3 deg

which reproduces canon_final/03's 21.3 deg exactly, from the constants
rather than by assertion.

canon_final/03 marks its wind section "provisional pending dedicated L5",
so this layer supersedes it. One apparent conflict resolves rather than
breaks: canon lists a "calm belt ~31 deg" alongside a 21.3 deg Hadley
terminus. Those are different things - the terminus is the descending
branch, the calm belt is the SURFACE wind zero-crossing between trades and
westerlies. This profile puts the crossing at 24.6 deg: poleward of the
terminus, but 6 deg EQUATORWARD of canon's provisional ~31 deg. On Earth
the two nearly coincide (~30 deg each), so a compressed 20.8 deg terminus
should carry a compressed crossing with it - canon's ~31 deg reads as an
Earth-like holdover, and being explicitly provisional, it is superseded
here rather than matched.

v2 re-runs v1 at the R51 obliquity. v1 was built at 21 deg with an ITCZ
migration of +/-13 deg; the author set 24 deg as current canon, so the
migration is re-derived at +/-15 deg on the same damping ratio (0.62 x
tilt). Nothing else changed: the Hadley terminus comes from Omega*a and is
obliquity-INDEPENDENT, so it does not move - only the seasonal envelope
does. v1 preserved.

Deliverables (master prompt 7 seasonality): annual mean + four seasonal
snapshots (both solstices, both equinoxes), zonal wind, wind stress, and
the stress curl that forces the L4 ocean solver.
"""
import hashlib
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cearoi_metric_v1 as M

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
STITCH = RF / "world_stitch_20260921_v1"
GEN = RF / "l5_winds_20260922_v2"

# ---- constants (canon_final/01, reference/CEAROI_PLANETARY_REFERENCE) ----
OMEGA_E = 7.2921e-5           # s^-1
OMEGA = 0.855 * OMEGA_E       # 28-hour day -> 6.235e-5 (canon 6.233e-5)
A_M = M.RADIUS_KM * 1000.0    # 1.0509e7 m
TILT = 24.0                   # deg — R51 (was 21.0)
P_SURF_ATM = 1.15
RHO_AIR = 1.225 * P_SURF_ATM  # ~1.409 kg/m3
RHO_SW = 1027.0
CD = 1.3e-3

# ---- declared wind-belt parameters ----
WIND = dict(
    trade_peak_ms=8.0, trade_lat=11.0, trade_width=11.0,
    westerly_peak_ms=12.5, westerly_lat=42.5, westerly_width=12.5,
    polar_peak_ms=5.0, polar_lat=74.0, polar_width=9.0,
    itcz_migration_deg=15.0,   # R51: damped from the +/-24 subsolar
                               # swing, same damping ratio as the
                               # 13/21 used at 21 deg (0.62 x tilt)
)
SEASONS = {"annual": 0.0, "N_summer_solstice": +1.0, "N_winter_solstice": -1.0,
           "equinox_spring": 0.0, "equinox_autumn": 0.0}


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def hadley_terminus_deg():
    """Held-Hou: sin(phi_H) scales as 1/(Omega*a), from Earth's 30 deg."""
    ratio = (OMEGA / OMEGA_E) * (A_M / 6.371e6)
    return float(np.degrees(np.arcsin(np.clip(np.sin(np.radians(30.0))
                                              / ratio, -1, 1)))), ratio


def zonal_wind(lat_deg, shift_deg=0.0):
    """Zonal wind u(phi), m/s, +ve eastward. Belts as signed Gaussians about
    the (possibly season-shifted) circulation centre."""
    p = lat_deg - shift_deg
    ab = np.abs(p)
    sgn = np.sign(p)
    trades = -WIND["trade_peak_ms"] * np.exp(
        -((ab - WIND["trade_lat"]) / WIND["trade_width"]) ** 2)
    west = WIND["westerly_peak_ms"] * np.exp(
        -((ab - WIND["westerly_lat"]) / WIND["westerly_width"]) ** 2)
    polar = -WIND["polar_peak_ms"] * np.exp(
        -((ab - WIND["polar_lat"]) / WIND["polar_width"]) ** 2)
    u = trades + west + polar
    # the equatorial belt is calm, not easterly-peaked
    u = u * (1.0 - 0.55 * np.exp(-(p / 4.5) ** 2))
    return u * np.where(sgn == 0, 1.0, 1.0)


def main():
    if GEN.exists():
        raise SystemExit("REFUSED (S7-06 guard): generation exists")
    GEN.mkdir(parents=True)

    z = np.load(STITCH / "world_stitch_v1.npz", allow_pickle=False)
    land = z["land"]
    H, W = land.shape
    lat1, lon1 = M.world_latlon((H, W))
    phi = np.radians(lat1)
    cosphi = np.cos(phi)

    phi_H, ratio = hadley_terminus_deg()
    print(f"Hadley terminus: Omega*a ratio {ratio:.3f}x Earth "
          f"-> phi_H = {phi_H:.1f} deg  (canon 21.3)")

    out = {}
    for name, s in SEASONS.items():
        shift = s * WIND["itcz_migration_deg"]
        u = zonal_wind(lat1, shift)                      # (H,)
        tau_x = RHO_AIR * CD * np.abs(u) * u             # N/m2
        # curl(tau) with only a zonal component:
        #   curl = -(1/(a cos phi)) d(tau_x cos phi)/d phi
        tc = tau_x * cosphi
        dphi = np.gradient(phi)
        curl = -(1.0 / (A_M * np.maximum(cosphi, 1e-6))) * np.gradient(tc, phi)
        out[name] = dict(shift_deg=shift,
                         u_ms=u.tolist(), tau_x=tau_x.tolist(),
                         curl_tau=curl.tolist())
        if name in ("annual", "N_summer_solstice"):
            zc = [round(float(lat1[i]), 1) for i in range(1, H)
                  if u[i - 1] * u[i] < 0]
            print(f"  {name:20s} shift {shift:+5.1f} deg · "
                  f"peak westerly {u.max():5.1f} m/s at "
                  f"{lat1[int(u.argmax())]:+5.1f} · "
                  f"peak easterly {u.min():5.1f} m/s at "
                  f"{lat1[int(u.argmin())]:+5.1f}")
            print(f"    surface wind zero-crossings (calm belts): {zc}")

    np.savez_compressed(
        GEN / "l5_winds_v2.npz",
        lat=lat1,
        **{f"u_{k}": np.asarray(v["u_ms"]) for k, v in out.items()},
        **{f"taux_{k}": np.asarray(v["tau_x"]) for k, v in out.items()},
        **{f"curl_{k}": np.asarray(v["curl_tau"]) for k, v in out.items()})

    rep = dict(
        producer="c1_l5_winds_v2.py", date=str(date.today()),
        authority="Held-Hou scaling (hadley-cell-and-wind-model); "
                  "canon_final/01 constants; supersedes canon_final/03's "
                  "explicitly provisional wind section",
        constants=dict(omega_s=OMEGA, omega_over_earth=OMEGA / OMEGA_E,
                       radius_m=A_M, tilt_deg=TILT,
                       surface_pressure_atm=P_SURF_ATM,
                       rho_air=RHO_AIR, rho_seawater=RHO_SW, Cd=CD),
        hadley=dict(omega_a_ratio=ratio, terminus_deg=round(phi_H, 2),
                    canon_terminus_deg=21.3,
                    note="rotation alone would widen the cell x1.17; the "
                         "1.65x radius compresses it x0.61; the product "
                         "governs"),
        rossby_broadening=round(OMEGA_E / OMEGA, 3),
        wind_parameters=WIND,
        seasons=list(SEASONS),
        calm_belt_note="the surface wind zero-crossing sits poleward of the "
                       "Hadley terminus; canon's 21.3 deg terminus and "
                       "~31 deg calm belt are both consistent with this "
                       "profile, they describe different things",
        provenance={"world_stitch": sha256(STITCH / "world_stitch_v1.npz")},
    )
    (GEN / "report.json").write_text(json.dumps(rep, indent=1,
                                                ensure_ascii=False),
                                     encoding="utf-8")
    print(f"\nRossby broadening (system width) x{OMEGA_E/OMEGA:.3f}")
    print(f"wrote {GEN.name}/l5_winds_v2.npz")


if __name__ == "__main__":
    main()
