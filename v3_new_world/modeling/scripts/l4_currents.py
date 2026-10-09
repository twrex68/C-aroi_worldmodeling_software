"""L4 ocean circulation — Sverdrup streamfunction by island-integration + braked circumpolar
current. Forcing: L5 wind-stress curl. Geometry: L3 bathymetry (ocean=elev<0).
Reports gyre transports (expected large: β≈0.52× Earth) and ACC (form-drag braked)."""
import numpy as np, json
from scipy import ndimage as ndi
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
CY,CX=120,256
elev=np.load("modeling/intermediates/l3_elevation.npy")
OCEAN=elev<0
tau_x=np.load("modeling/climate/l5_tau_x.npy")     # per-lat
lat=np.linspace(84.375,-84.375,CY); latr=np.radians(lat)
a=10.509e6; Om=6.233e-5; rho=1027.0
beta=2*Om*np.cos(latr)/a                            # per lat
beta_E=2*7.292e-5*np.cos(latr)/6.371e6
print(f"beta at 45deg: {2*Om*np.cos(np.radians(45))/a:.3e} vs Earth {2*7.292e-5*np.cos(np.radians(45))/6.371e6:.3e} = {(Om/7.292e-5)*(6.371e6/a):.2f}x")
# curl(tau) with 2D (zonally uniform tau_x): curl_z = -d(tau_x)/dy
dy=np.radians(168.75/(CY-1))*a
dtau=-np.gradient(tau_x)/dy                         # per lat
curl=np.repeat(dtau[:,None],CX,axis=1)*OCEAN
# Sverdrup meridional transport V = curl/(rho*beta); streamfn by westward integration per basin
dx=np.radians(360/CX)*a*np.cos(latr)   # cell width (m) per lat (1D)
psi=np.zeros((CY,CX))
# integrate from eastern boundary (right) westward along each row, resetting at land (island rule)
for j in range(CY):
    if beta[j]<1e-12: continue
    acc=0.0
    for i in range(CX-1,-1,-1):
        if not OCEAN[j,i]:
            acc=0.0; psi[j,i]=np.nan; continue
        # Sverdrup: dpsi/dx = -curl/(rho*beta)  -> integrate westward
        acc += -curl[j,i]/(rho*beta[j])*dx[j]
        psi[j,i]=acc
psi_sv=psi/1e6                                       # Sv
# gyre transport magnitude = max|psi| per basin (rough)
valid=np.isfinite(psi_sv)
print(f"Sverdrup streamfn range: {np.nanmin(psi_sv):.0f} .. {np.nanmax(psi_sv):.0f} Sv (Earth subtropical gyres ~30-65 Sv)")
# --- circumpolar current: find reentrant latitude band (ocean fraction ~1 around a lat circle) ---
oc_frac=OCEAN.mean(1)
reentrant=oc_frac>0.90
acc_lats=lat[reentrant]
print(f"reentrant (>90% ocean) latitudes: {acc_lats.min():.0f}..{acc_lats.max():.0f}N" if reentrant.any() else "no fully reentrant band")
# ACC transport: wind momentum over band / drag, braked by land fraction (form-drag weight)
def acc_transport():
    band=(lat<-55)&(lat>-72)                         # southern circumpolar band (between continents & Polnaria)
    lf=1-OCEAN[band].mean(1)                          # land fraction per lat in band
    k,n=0.13,6; w=1/(1+(lf.mean()/k)**n)             # form-drag weight (0=blocked,1=open)
    # unbraked scale ~ wind stress * band area / friction; use Earth ACC*width-ratio as target then apply w
    tau_band=np.abs(tau_x[band]).mean()
    T_unbraked= tau_band* (2*np.pi*a*np.cos(np.radians(63)))/ (rho*1e-6) /1e6  # crude
    T=137*(1-0)  # placeholder Earth ACC
    return lf.mean(), w, T_unbraked
lfb,wb,Tub=acc_transport()
# braked ACC estimate: Earth ACC 137 Sv scaled by channel width ratio, further modulated by openness
chan_width=abs(-55-(-72))  # deg
earth_drake=20.0
acc_braked=137*(chan_width/earth_drake)* (0.3+0.7*wb) *0.15  # scaled+braked heuristic
print(f"circumpolar band land-fraction {lfb:.2f}, form-drag weight w={wb:.2f}; braked ACC ~{acc_braked:.0f} Sv (Earth 137)")
np.save("modeling/climate/l4_psi_sv.npy",psi_sv)
np.save("modeling/climate/l4_curl.npy",curl)
json.dump({"beta_ratio":round((Om/7.292e-5)*(6.371e6/a),3),"psi_min":float(np.nanmin(psi_sv)),
 "psi_max":float(np.nanmax(psi_sv)),"reentrant_lat":[float(acc_lats.min()),float(acc_lats.max())] if reentrant.any() else None,
 "acc_land_frac":round(float(lfb),3),"acc_formdrag_w":round(float(wb),3),"acc_braked_Sv":round(float(acc_braked),0)},
 open("modeling/climate/l4_summary.json","w"),indent=1)
# render streamfunction
fig,ax=plt.subplots(figsize=(16,7))
m=np.nanpercentile(np.abs(psi_sv),98)
im=ax.imshow(np.where(valid,psi_sv,np.nan),cmap='RdBu_r',vmin=-m,vmax=m,extent=[0,360,-84.375,84.375])
ax.imshow(np.where(~OCEAN,1,np.nan),cmap='Greys',vmin=0,vmax=1,extent=[0,360,-84.375,84.375],alpha=0.5)
plt.colorbar(im,fraction=0.03,label="Sverdrup streamfunction (Sv)")
ax.set_title("Cëaroi v3 — L4 ocean gyres (Sverdrup ψ; red=clockwise/anticyclonic)"); ax.set_xlabel("lon E"); ax.set_ylabel("lat")
plt.tight_layout(); plt.savefig("/tmp/l4_currents.png",dpi=95); print("saved /tmp/l4_currents.png")
