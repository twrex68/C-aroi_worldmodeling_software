"""L4.5 EBM - uniform sin(lat) grid (equal-area, energy-conserving).
D=0.72 (balanced ocean heat transport, +10% vs Earth; Tyler 2026-09-16).
Smooth ice-albedo feedback (North-style tanh ramp) iterated to convergence -> stable, unique
solution with a real high-latitude ice zone and 0C isotherm (no imposed ice line).
A bisected so equilibrated global mean = canon 13.9C (1.05x Earth greenhouse); resulting
planetary albedo ~0.30, consistent with the greenhouse derivation."""
import numpy as np, json
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
n=181
x=np.linspace(-1+1e-6,1-1e-6,n); lat=np.degrees(np.arcsin(x)); dx=x[1]-x[0]
A0=0.29        # ice-free albedo (ocean+land, flat)
AICE=0.50      # effective ice/snow albedo (zonal, partial-cover)
T0=-2.0; W=5.0 # albedo ramp center / width (deg C)
S0C=1361.2*0.958/4; B=2.09; D=0.72; OBL=24.0

def annual_insol(o):
    o=np.radians(o); phi=np.arcsin(x); days=np.linspace(0,2*np.pi,240); S=np.zeros(n)
    for d in days:
        dec=np.arcsin(np.sin(o)*np.sin(d)); cosH=-np.tan(phi)*np.tan(dec)
        H=np.arccos(np.clip(cosH,-1,1)); S+=H*np.sin(phi)*np.sin(dec)+np.cos(phi)*np.cos(dec)*np.sin(H)
    S/=len(days); S=np.clip(S,0,None); S/=S.mean(); return S

def ramp(T): return A0+(AICE-A0)*0.5*(1-np.tanh((T-T0)/W))
def solve(S,S0,alpha,A):
    Sabs=S0*S*(1-alpha); M=np.zeros((n,n)); b=Sabs-A
    for i in range(1,n-1):
        xm=(x[i]+x[i-1])/2; xp=(x[i]+x[i+1])/2; cm=1-xm**2; cp=1-xp**2
        M[i,i]=B+D*(cm+cp)/dx**2; M[i,i-1]=-D*cm/dx**2; M[i,i+1]=-D*cp/dx**2
    M[0,0]=1;M[0,1]=-1;b[0]=0; M[-1,-1]=1;M[-1,-2]=-1;b[-1]=0
    return np.linalg.solve(M,b)
def run(S,S0,A):
    al=np.full(n,A0); T=solve(S,S0,al,A)
    for _ in range(400):
        al=0.15*ramp(T)+0.85*al; Tn=solve(S,S0,al,A)
        if np.max(np.abs(Tn-T))<1e-5: T=Tn; break
        T=Tn
    return T,al
def tuneA(S,S0,target):
    lo,hi=180.0,230.0
    for _ in range(45):
        A=(lo+hi)/2; T,_=run(S,S0,A)
        if T.mean()>target: lo=A
        else: hi=A
    return (lo+hi)/2
def iso0(T):  # 0C isotherm latitude (NH), robust to monotonicity
    nh=lat>=0; Tn=T[nh]; Ln=lat[nh]
    if not (Tn.min()<0<Tn.max()): return 90.0
    for i in range(len(Ln)-1):
        if (Tn[i]-0)*(Tn[i+1]-0)<0:
            return Ln[i]+(0-Tn[i])*(Ln[i+1]-Ln[i])/(Tn[i+1]-Tn[i])
    return 90.0
def stats(T,al):
    gm=T.mean(); eq=T[n//2]; po=T[-1]; trop=T[np.abs(lat)<=23.44].mean()
    nh=lat>=0; edge=A0+0.5*(AICE-A0); ice=al[nh]>=edge
    il=lat[nh][ice].min() if ice.any() else 90.0
    return gm,trop,eq,po,iso0(T),il,al.mean()

Sc=annual_insol(OBL); Ac=tuneA(Sc,S0C,13.9); Tc,alc=run(Sc,S0C,Ac)
g,tr,eq,po,iso,il,palb=stats(Tc,alc)
print(f"CEAROI D={D} A={Ac:.2f}: global {g:.2f} tropical {tr:.2f} equator {eq:.2f} pole {po:.2f}")
print(f"  0C isotherm {iso:.1f}N | ice-edge {il:.1f}deg | planetary albedo {palb:.3f}")
print("  T at 40/50/60/70/80N:", [round(float(np.interp(L,lat[lat>=0],Tc[lat>=0])),1) for L in (40,50,60,70,80)])

# Earth reference (same scheme, D=0.65) for the figure
Se=annual_insol(23.44)
gD=D; D=0.65; Ae=tuneA(Se,1361.2/4,14.9); Te,ale=run(Se,1361.2/4,Ae); D=gD
es=stats(Te,ale); print(f"EARTH ref D=0.65 A={Ae:.1f}: "+" ".join(f"{v:.1f}" for v in es[:5]))

np.save("modeling/climate/l45_T_lat.npy",Tc); np.save("modeling/climate/l45_lat.npy",lat)
np.save("modeling/climate/l45_albedo.npy",alc)
json.dump({"grid":"uniform sin(lat), n=181","model":"1D annual-mean EBM, smooth (tanh) ice-albedo feedback iterated to convergence",
 "params":{"D":D,"A":round(float(Ac),2),"B":B,"albedo_icefree":A0,"albedo_ice":AICE,
   "albedo_ramp_center_C":T0,"albedo_ramp_width_C":W,"insol_x":0.958,"S0_Wm2":round(S0C*4,1),"obliquity_deg":OBL},
 "ceroi":{"global_mean_C":round(float(g),2),"tropical_mean_C":round(float(tr),2),"equator_C":round(float(eq),2),
   "pole_C":round(float(po),2),"isotherm0_lat_N":round(float(iso),1),"iceedge_lat_deg":round(float(il),1),
   "planetary_albedo":round(float(palb),3)},
 "earth_ref":{"D":0.65,"A":round(float(Ae),1),"stats":[round(float(v),1) for v in es[:5]]},
 "note":"D=0.72 balanced (Tyler). Smooth ice-albedo gives a stable unique solution (avoids the hard-step marginal-branch instability). Annual-mean ice zone poleward of ~73deg; the full Polnaria sheet is a land+elevation+seasonal (polar-night) phenomenon resolved at L9. Mean held at canon 13.9C; planetary albedo ~0.30."},
 open("modeling/climate/l45_ebm.json","w"),indent=1)

fig,ax=plt.subplots(1,2,figsize=(13,6))
ax[0].plot(Te,lat,color='0.5',lw=2,label=f"Earth ref ({Te.mean():.1f}°C)")
ax[0].plot(Tc,lat,color='C0',lw=2.5,label=f"Cëaroi D=0.72 ({g:.1f}°C)")
ax[0].axvline(0,color='c',ls=':'); ax[0].axhline(0,color='k',lw=.3)
ax[0].axhline(il,color='navy',ls='--',lw=.8); ax[0].axhline(-il,color='navy',ls='--',lw=.8)
ax[0].set_ylabel("latitude"); ax[0].set_xlabel("annual-mean T (°C)")
ax[0].set_title(f"Cëaroi v3 EBM — ice-albedo, D=0.72\nice-edge ±{il:.0f}°, 0°C isotherm {iso:.0f}°, pole {po:.1f}°C")
ax[0].legend(); ax[0].grid(alpha=.3)
ax[1].plot(lat,Tc,color='C0',lw=2.5)
ax[1].plot(lat,(alc-A0)/(AICE-A0)*10-15,color='navy',lw=1,ls=':',label="ice fraction (scaled)")
ax[1].axhline(0,color='c',ls=':'); ax[1].axvspan(il,84.375,color='b',alpha=.10); ax[1].axvspan(-84.375,-il,color='b',alpha=.10)
ax[1].text((il+84)/2,10,"ice\nzone",ha='center',color='navy',fontsize=9)
ax[1].set_xlabel("latitude"); ax[1].set_ylabel("annual-mean T (°C)")
ax[1].set_title("Temperature & ice extent vs latitude"); ax[1].legend(fontsize=8); ax[1].grid(alpha=.3)
plt.tight_layout(); plt.savefig("/tmp/l45_ebm.png",dpi=110); print("saved")
