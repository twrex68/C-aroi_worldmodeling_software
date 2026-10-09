"""L5 winds — Hadley/belt model for Cëaroi v3 (28-hr day, tilt 24°).
Annual-mean Hadley terminus 21.3° (Held-Hou, 28-hr day). Seasonal ITCZ migration from
tilt 24° (ocean-damped). Zonal wind profile u(lat), surface wind-stress tau_x, and wind-
stress curl (forcing for L4 ocean gyres). Outputs arrays + figure. Preserves data."""
import numpy as np, json
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
CY,CX=120,256
lat=np.linspace(84.375,-84.375,CY); latr=np.radians(lat)
TILT=24.0
# --- belt latitudes ---
phi_H=21.3               # annual-mean Hadley terminus (28-hr day, from skill)
# subsolar oscillates +-TILT; ITCZ migration ocean-damped ~0.7*tilt over mixed surface
itcz_mig=round(0.80*TILT,1)     # ~16.8 deg
itcz_mean=3.0            # slight N bias (more N land) annual-mean ITCZ
subtrop_high=phi_H+4     # horse latitudes ~25
westerly_core=42.0
polar_front=58.0        # subpolar low (compressed from Earth 60)
# --- zonal wind u(lat): + = westerly, - = easterly ---
def uprofile(l):
    a=np.zeros_like(l)
    for i,L in enumerate(l):
        AL=abs(L)
        if AL<phi_H:            a[i]=-6*np.cos(np.radians(L/phi_H*90))      # trades (easterly)
        elif AL<subtrop_high:   a[i]= 0.0                                   # subtropical calm
        elif AL<polar_front:    a[i]= 12*np.sin(np.radians((AL-subtrop_high)/(polar_front-subtrop_high)*180))  # westerlies
        else:                   a[i]=-5*np.sin(np.radians((AL-polar_front)/(84-polar_front)*180))  # polar easterlies
    return a
u=uprofile(lat)                        # m/s zonal, per latitude
# --- wind stress tau_x = rho_air * Cd * |u| * u ---
rho_air=1.435; Cd=1.3e-3
tau_x=rho_air*Cd*np.abs(u)*u           # N/m^2
# 2D fields (zonally uniform first pass)
U2=np.repeat(u[:,None],CX,axis=1)
TAU=np.repeat(tau_x[:,None],CX,axis=1)
# wind stress curl = -d(tau_x)/dy  (drives Sverdrup transport)
a_planet=10509e3  # m
dy=np.radians(168.75/ (CY-1))*a_planet
curl=-np.gradient(TAU,axis=0)/dy
np.save("modeling/climate/l5_u.npy",u); np.save("modeling/climate/l5_tau_x.npy",tau_x)
np.save("modeling/climate/l5_tau_field.npy",TAU); np.save("modeling/climate/l5_curl.npy",curl)
belts={"tilt":TILT,"hadley_terminus_annual":phi_H,"itcz_mean":itcz_mean,"itcz_migration":itcz_mig,
 "itcz_summer_N":round(itcz_mean+itcz_mig,1),"itcz_summer_S":round(itcz_mean-itcz_mig,1),
 "subtropical_high":subtrop_high,"westerly_core":westerly_core,"polar_front":polar_front,
 "belts":{"trades":[0,phi_H],"subtropical_high":[phi_H,subtrop_high],"westerlies":[subtrop_high,polar_front],"polar_easterlies":[polar_front,84]}}
json.dump(belts,open("modeling/climate/l5_belts.json","w"),indent=1)
print(json.dumps(belts,indent=1))
# figure
fig,ax=plt.subplots(1,2,figsize=(15,6))
ax[0].plot(u,lat,'b'); ax[0].axvline(0,color='k',lw=.5); ax[0].set_ylabel("lat"); ax[0].set_xlabel("zonal wind u (m/s)")
ax[0].set_title("Zonal wind profile (+=westerly)")
for y in [phi_H,-phi_H,subtrop_high,-subtrop_high,polar_front,-polar_front]: ax[0].axhline(y,color='grey',ls=':',lw=.6)
ax[0].axhspan(itcz_mean-itcz_mig,itcz_mean+itcz_mig,color='green',alpha=0.15)
ax[0].grid(alpha=.3)
ax[1].plot(tau_x,lat,'r'); ax[1].axvline(0,color='k',lw=.5); ax[1].set_xlabel("wind stress τx (N/m²)"); ax[1].set_title("Surface wind stress")
ax[1].grid(alpha=.3)
plt.tight_layout(); plt.savefig("/tmp/l5_winds.png",dpi=100)
print("\nsaved /tmp/l5_winds.png")
print(f"ITCZ envelope: {itcz_mean-itcz_mig:.0f}°..{itcz_mean+itcz_mig:.0f}° (summer N edge of Hadley ~{phi_H+itcz_mig:.0f}°)")
