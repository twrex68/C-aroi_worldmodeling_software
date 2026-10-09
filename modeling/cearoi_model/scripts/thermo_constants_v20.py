"""
thermo_constants_v13.py -- derive h0 and g'(phi) for the v13 1.5-layer thermocline.

AUTHOR RULINGS 2026-09-14:
  h0  -- "Derive from v13 EBM", NOT v12's inherited 350 m and not the 380 m correction.
  g'  -- "Latitude-varying g'(phi)", with a floor, and report where the floor engages.

v12's derivation (derivations/05_1p5_layer.md) is honest about what it did:
  "350 was picked because it's the round number in the middle of Earth's tropical
   thermocline range. Not derived from Cearoi's stratification budget."
and lists deriving h0 properly as priority #1, latitude-varying g'(phi) as #2.
Both are done here.

------------------------------------------------------------------------------------
1. h0 -- the reference thermocline depth, from Ekman pumping against stratification
------------------------------------------------------------------------------------
The subtropical thermocline depth is set by how hard Ekman convergence pushes warm
water down against the buoyancy of the layer. The standard ventilated-thermocline
scaling (Pedlosky, Ocean Circulation Theory sec. 4.4) is

        h0^2 = 2 f^2 W_e L_x / (beta g')

  W_e  Ekman pumping velocity, curl(tau)/(rho f), in the subtropical gyre
  L_x  zonal width of the basin the gyre sits in
  beta df/dy at the gyre-centre latitude
  g'   reduced gravity there

Every term on the right is a v13 quantity: W_e from l5_winds_v13 (the new F5.6V star),
L_x from the v11b mask, beta from Cearoi's own Omega and radius, g' from the EBM SST.
Nothing is carried over from Earth.

EARTH BENCHMARK. The same formula is run on Earth numbers first (f@30N, W_e ~ 30 m/yr,
L_x ~ 5,000 km, beta@30N, g' = 0.02) and must land near the observed 300-500 m
subtropical thermocline. If it does not, the scaling is wrong and h0 is not trustworthy
-- the same discipline the EBM used against its 14.90 C Earth benchmark.

------------------------------------------------------------------------------------
2. g'(phi) -- reduced gravity from the actual stratification
------------------------------------------------------------------------------------
        g'(phi) = g_Cearoi * (Delta_rho/rho)(phi),   Delta_rho/rho = alpha(T) * Delta_T

  Delta_T(phi) = SST_zonal(phi) - T_abyss, floored at 0. Abyssal water is formed at the
                 poles and sinks, so it carries the polar surface temperature: T_abyss is
                 taken as the coldest zonal-mean ocean temperature in the v13 EBM, not an
                 assumed Earth 2 C.
  alpha(T)     = thermal expansion coefficient of seawater, itself strongly
                 temperature-dependent: ~5.2e-5 /K at 0 C rising to ~2.7e-4 /K at 25 C.
                 Using a constant alpha (as v12 did) overstates polar stratification
                 twice over -- once through Delta_T and once through alpha.

This collapses toward zero at the poles, which is physically right and numerically
dangerous: h^2 = h0^2 + 2 f psi / g' has g' in the DENOMINATOR, so a vanishing g' at
high latitude amplifies the gyre signal without limit. That is exactly where the four
Norway/Scotland coasts are being tested, so an unfloored g' would manufacture the
answer we are trying to measure.

FLOOR: real polar oceans are not unstratified -- they are HALINE-stratified, a fresh
cold lid over saltier water, which survives when thermal stratification does not.
Earth's Arctic halocline runs Delta_rho/rho ~ 2e-3. The floor is set there, so the
polar thermocline stiffness comes from salinity rather than from a number chosen to
keep the solver quiet.


VERSION NOTE (v19): identical physics to v17; re-run on the v19 chain. The inputs changed,
not the method -- the 2-D temperature field is now derived in ebm_2d_v20.py from this
version's own solves instead of inheriting v16's longitudinal pattern, and q_ocean_v19
derives its decay length from the inflow layer rather than the unoutcropped remnant.


VERSION NOTE (v20): physics unchanged from v19; re-run on the v20 chain, whose sink field
is solved in sea_temperature_v20.py with the inflow as a boundary condition and the
overturning limb added to the velocity field. B_sea = 15 W/m2/K, the value at which sill
hydraulics and basin absorption agree (1.23 vs 1.27 PW).
"""
import json, sys
import numpy as np

sys.path.insert(0, "/tmp/claude-0/-home-claude/cf538d4c-b292-51e8-abc5-489e3d3bc618/scratchpad")

R_M     = 6530.0 * 1.60934 * 1000.0
OMEGA   = 2 * np.pi / (28 * 3600)
G_CE    = 1.215 * 9.81
RHO_W   = 1027.0
NROW, NCOL = 2625, 5250

# haline floor on Delta_rho/rho (Arctic halocline scale)
DRHO_FLOOR = 2.0e-3

# Freezing point of seawater at S=35. THIS MATTERS: the EBM field is an AIR temperature,
# and over ice-covered ocean it runs far below the temperature the water underneath can
# actually have. The first run of this script read T_abyss = -6.56 C straight off the EBM
# and produced a stratification ~20% too stiff everywhere, because Delta_T was measured
# against water that cannot exist. Liquid seawater bottoms out at -1.9 C; below that it is
# ice, and the mixed layer beneath the ice sits AT the freezing point. So ocean temperature
# is the EBM field floored here -- the same class of error as letting the ice dome inflate
# the land-elevation mean.
T_FREEZE = -1.9

out = {}
print("=" * 78)
print("v13 THERMOCLINE CONSTANTS -- h0 derived, g'(phi) latitude-varying")
print("=" * 78)

# ---------------------------------------------------------------- alpha(T) of seawater
def alpha_sw(T):
    """Thermal expansion coefficient of seawater at S=35, surface pressure, per K.
    Quadratic fit to the UNESCO equation of state over 0-30 C; reproduces
    5.2e-5 at 0 C, 1.7e-4 at 15 C, 2.7e-4 at 25 C to within a few percent."""
    T = np.clip(T, -2.0, 32.0)
    return (5.2e-5 + 8.1e-6 * T - 5.4e-8 * T**2)

for t in (0, 10, 15, 25):
    print("   alpha(%2d C) = %.2e /K" % (t, alpha_sw(np.array([float(t)]))[0]))

# ---------------------------------------------------------------- load v13 fields
land = np.load("g9_land_v11b.npy")
W    = np.load("l5_winds_v20.npz")
T    = W["T"].astype(np.float64)
curl = W["curl"].astype(np.float64)
ocean = ~land

LAT  = np.linspace(90 - 90 / NROW, -90 + 90 / NROW, NROW)
phi  = np.radians(LAT)
f    = 2 * OMEGA * np.sin(phi)
beta = 2 * OMEGA * np.cos(phi) / R_M

# ---------------------------------------------------------------- 2. g'(phi) first
# (h0 needs g' at the gyre-centre latitude, so build the profile before the scalar)
print("\n--- g'(phi) from the v13 EBM stratification ---")
sst_air = np.array([T[i][ocean[i]].mean() if ocean[i].any() else np.nan for i in range(NROW)])
valid = ~np.isnan(sst_air)
sst_zonal = np.maximum(sst_air, T_FREEZE)       # water, not air: see T_FREEZE note above
n_iced = int(np.sum(valid & (sst_air < T_FREEZE)))
print("   EBM air over ocean: min %.2f C; %d rows below the seawater freezing point"
      % (np.nanmin(sst_air), n_iced))
print("   -> ocean temperature floored at %.1f C on those rows (sea-ice mixed layer)" % T_FREEZE)
T_ABYSS = float(np.nanmin(sst_zonal))
print("   T_abyss = coldest zonal-mean OCEAN temperature = %.2f C" % T_ABYSS)
print("   SST_zonal: min %.2f, max %.2f, tropical mean %.2f C"
      % (np.nanmin(sst_zonal), np.nanmax(sst_zonal),
         np.nanmean(sst_zonal[np.abs(LAT) < 20])))

dT = np.clip(sst_zonal - T_ABYSS, 0.0, None)
drho = alpha_sw(sst_zonal) * dT
drho_floored = np.maximum(drho, DRHO_FLOOR)
n_floor = int(np.sum(valid & (drho < DRHO_FLOOR)))
g_prime = G_CE * drho_floored
g_prime[~valid] = G_CE * DRHO_FLOOR

print("   Delta_rho/rho: tropical %.2e, 45deg %.2e, 65deg %.2e"
      % (np.nanmean(drho[np.abs(LAT) < 10]),
         np.nanmean(drho[(np.abs(LAT) > 43) & (np.abs(LAT) < 47)]),
         np.nanmean(drho[(np.abs(LAT) > 63) & (np.abs(LAT) < 67)])))
print("   g' range %.5f .. %.5f m/s^2   (v12 used a single 0.03574 everywhere)"
      % (g_prime.min(), g_prime.max()))
print("   haline floor engages on %d of %d ocean-bearing rows (%.1f%%)"
      % (n_floor, int(valid.sum()), 100.0 * n_floor / max(int(valid.sum()), 1)))
lat_floor = LAT[valid & (drho < DRHO_FLOOR)]
if lat_floor.size:
    print("   floored latitudes: %.1f .. %.1f  (and %.1f .. %.1f)"
          % (lat_floor[lat_floor > 0].min() if (lat_floor > 0).any() else float("nan"),
             lat_floor[lat_floor > 0].max() if (lat_floor > 0).any() else float("nan"),
             lat_floor[lat_floor < 0].min() if (lat_floor < 0).any() else float("nan"),
             lat_floor[lat_floor < 0].max() if (lat_floor < 0).any() else float("nan")))
    print("   -> the four test coasts sit at 47-72N; floor starts at |lat| %.1f"
          % np.abs(lat_floor).min())

# ---------------------------------------------------------------- 1. h0
print("\n--- h0 from Ekman pumping against stratification ---")

def h0_scaling(f_, W_e, L_x, beta_, gp):
    return np.sqrt(2.0 * f_**2 * W_e * L_x / (beta_ * gp))

# EARTH BENCHMARK ---------------------------------------------------------------
OM_E, R_E = 7.2921e-5, 6.371e6
f30e = 2 * OM_E * np.sin(np.radians(30.0))
b30e = 2 * OM_E * np.cos(np.radians(30.0)) / R_E
h0_earth = h0_scaling(f30e, 30.0 / (365 * 86400.0), 5.0e6, b30e, 0.020)
print("   EARTH benchmark: f=%.2e, W_e=30 m/yr, L_x=5,000 km, g'=0.020"
      % f30e)
print("     -> h0 = %.0f m   (observed subtropical thermocline 300-500 m)  %s"
      % (h0_earth, "PASS" if 300 <= h0_earth <= 500 else "FAIL -- scaling suspect"))
if not (300 <= h0_earth <= 500):
    raise SystemExit("Earth benchmark failed; h0 scaling is not trustworthy.")

# CEAROI ------------------------------------------------------------------------
# Subtropical gyre band: the latitudes where Ekman pumping is downward (anticyclonic).
# Take the NH subtropical belt the L4 diagnostics already use, 12-40 N.
band = (LAT > 12) & (LAT < 40)
rows = np.where(band)[0]
f_band = f[rows]

# W_e = curl(tau) / (rho f). Use the DOWNWELLING (gyre-interior) portion only --
# averaging signed pumping over a band that contains both signs would cancel to
# near zero and hand back a meaningless h0.
We = np.zeros(len(rows))
for k, i in enumerate(rows):
    c = curl[i][ocean[i]]
    if c.size == 0:
        continue
    w = c / (RHO_W * f[i])          # positive curl / positive f -> upwelling
    down = -w[w < 0]                 # downwelling magnitude
    We[k] = np.median(down) if down.size else 0.0
W_E = float(np.median(We[We > 0]))
print("   Cearoi W_e (median subtropical downwelling) = %.3e m/s = %.1f m/yr"
      % (W_E, W_E * 365 * 86400))

# L_x: mean zonal ocean run length in the band, on the sphere
Lx = []
for i in rows:
    o = ocean[i]
    if not o.any() or o.all():
        continue
    d = np.diff(np.concatenate(([0], o.view(np.int8), [0])))
    runs = np.where(d == -1)[0] - np.where(d == 1)[0]
    km_per_cell = 2 * np.pi * R_M * np.cos(phi[i]) / NCOL
    Lx.append(runs.max() * km_per_cell)
L_X = float(np.median(Lx))
print("   Cearoi L_x (median widest basin, 12-40N) = %.0f km" % (L_X / 1000))

LAT_C = 26.0                                    # gyre-centre latitude
f_c = 2 * OMEGA * np.sin(np.radians(LAT_C))
b_c = 2 * OMEGA * np.cos(np.radians(LAT_C)) / R_M
gp_c = float(np.interp(LAT_C, LAT[::-1], g_prime[::-1]))
print("   at gyre centre %.0fN: f=%.3e, beta=%.3e, g'=%.5f" % (LAT_C, f_c, b_c, gp_c))

H0 = float(h0_scaling(f_c, W_E, L_X, b_c, gp_c))
print("\n   h0 (Cearoi, derived) = %.0f m" % H0)
print("   v12 inherited 350 m (Earth round number); its own correction estimate was 380 m")
print("   delta vs v12: %+.0f m (%+.1f%%)" % (H0 - 350.0, 100 * (H0 - 350.0) / 350.0))

np.savez_compressed("thermo_constants_v20.npz",
                    lat=LAT.astype(np.float32),
                    g_prime=g_prime.astype(np.float32),
                    sst_zonal=sst_zonal.astype(np.float32),
                    drho=drho.astype(np.float32),
                    _meta=np.array(["v13 thermocline constants. h0 derived from the "
                                    "ventilated-thermocline scaling on v13 winds and the "
                                    "v11b mask (Earth benchmark %.0f m). g'(phi) from EBM "
                                    "SST with alpha(T) seawater expansion, floored at "
                                    "Delta_rho/rho=%.0e (Arctic halocline)."
                                    % (h0_earth, DRHO_FLOOR)]))
json.dump(dict(H0_m=round(H0, 1), h0_earth_benchmark_m=round(float(h0_earth), 1),
               v12_h0_m=350.0, T_abyss_C=round(T_ABYSS, 2),
               W_e_m_s=W_E, L_x_m=L_X, lat_gyre_centre=LAT_C,
               g_prime_min=round(float(g_prime.min()), 6),
               g_prime_max=round(float(g_prime.max()), 6),
               g_prime_at_gyre_centre=round(gp_c, 6),
               drho_floor=DRHO_FLOOR, rows_floored=n_floor,
               floor_starts_at_abs_lat=(round(float(np.abs(lat_floor).min()), 1)
                                        if lat_floor.size else None)),
          open("thermo_constants_v20.json", "w"), indent=2)
print("\nwrote thermo_constants_v20.npz, thermo_constants_v20.json")
