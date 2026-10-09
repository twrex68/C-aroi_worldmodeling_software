"""L4.5b - 2D annual-mean temperature field (upgrade from zonal T(lat)).
 T2D(cell) = T_EBM(lat; D=0.80) - lapse*elevation + maritime(high-lat coastal warming).
D=0.80 chosen by Tyler (flatter gradient warms interiors); maritime term warms ocean-surrounded
high-latitude land a few C (annual-mean thermal moderation) WITHOUT flattening the whole gradient
or warming big continental Polnaria (its interior is far from coast + elevated + cold).
Polnaria's L3 orogeny keeps its cap frozen at all settings.
"""
import numpy as np, json
from scipy.ndimage import distance_transform_edt
n=181; x=np.linspace(-1+1e-6,1-1e-6,n); latE=np.degrees(np.arcsin(x)); dxx=x[1]-x[0]
def ai(o):
    o=np.radians(o); phi=np.arcsin(x); days=np.linspace(0,2*np.pi,240); S=np.zeros(n)
    for d in days:
        dec=np.arcsin(np.sin(o)*np.sin(d)); cosH=-np.tan(phi)*np.tan(dec)
        H=np.arccos(np.clip(cosH,-1,1)); S+=H*np.sin(phi)*np.sin(dec)+np.cos(phi)*np.cos(dec)*np.sin(H)
    S/=len(days); S=np.clip(S,0,None); S/=S.mean(); return S
Sc=ai(24.0); S0=1361.2*0.958/4; B=2.09; A0=0.29; AICE=0.50; T0=-2.0; W=5.0; D=0.80
def solve(al,A):
    Sab=S0*Sc*(1-al); M=np.zeros((n,n)); b=Sab-A
    for i in range(1,n-1):
        xm=(x[i]+x[i-1])/2; xp=(x[i]+x[i+1])/2; cm=1-xm**2; cp=1-xp**2
        M[i,i]=B+D*(cm+cp)/dxx**2; M[i,i-1]=-D*cm/dxx**2; M[i,i+1]=-D*cp/dxx**2
    M[0,0]=1;M[0,1]=-1;b[0]=0; M[-1,-1]=1;M[-1,-2]=-1;b[-1]=0
    return np.linalg.solve(M,b)
def run(A):
    al=np.full(n,A0); T=solve(al,A)
    for _ in range(400):
        al=0.15*(A0+(AICE-A0)*0.5*(1-np.tanh((T-T0)/W)))+0.85*al
        Tn=solve(al,A)
        if np.max(np.abs(Tn-T))<1e-5: T=Tn;break
        T=Tn
    return T
lo,hi=180.,230.
for _ in range(45):
    A=(lo+hi)/2
    if run(A).mean()>13.9: lo=A
    else: hi=A
A=(lo+hi)/2; Tlat=run(A)
# ---- grid ----
NY,NX=120,256; lat=84.375-(np.arange(NY)+0.5)*(168.75/NY)
land=np.load("modeling/intermediates/l1_land_grid.npy")
elev=np.load("modeling/intermediates/l3_elevation.npy").astype(float)
el=np.where(land,np.clip(elev,0,None),0.0)
pg=np.load("modeling/intermediates/polnaria_grid_mask.npy")
LAPSE=6.5/1000.0
# maritime warming lever
MMAX=5.0; DECAY_KM=600.0
dcell=distance_transform_edt(land)               # cells to nearest ocean
dkm=dcell*257.9                                   # N-S cell ~257.9 km
hi_w=np.clip((np.abs(lat)-40)/20,0,1)[:,None]     # 0 at 40deg ->1 at 60deg+
maritime=np.where(land&~pg, MMAX*hi_w*np.exp(-dkm/DECAY_KM), 0.0)  # exclude Polnaria: glaciated continent, no ocean moderation
Trow=np.interp(lat,latE,Tlat)
T2=np.repeat(Trow[:,None],NX,1)-LAPSE*el+maritime
np.save("modeling/climate/l45b_T2d.npy",T2)
np.save("modeling/climate/l45b_Tlat.npy",Trow)
def pc(c): return round(100*(land&c).sum()/land.sum(),1)
P=np.load("modeling/climate/l6_precip_annual.npy")
stats=dict(D=D,A=round(float(A),2),global_mean=round(float(Tlat.mean()),2),
  pole_sealevel=round(float(Tlat[-1]),2),maritime_max=MMAX,decay_km=DECAY_KM,lapse_C_per_km=6.5,
  land_meanT=round(float(T2[land].mean()),2),
  comfortable_pct=pc((P>=500)&(T2>3)&(T2<=16)),
  savannah_pct=pc((P>=250)&(P<600)&(T2>10)),
  tropical_pct=pc((P>=1000)&(T2>16)),
  cold_pct=pc(((P<600)&(T2<=3))|((P<250)&(T2<=10))),
  hot_desert_pct=pc((P<250)&(T2>10)),
  polnaria_meanT=round(float(T2[pg].mean()),1),polnaria_frozen_pct=round(100*float((T2[pg]<-2).mean()),0))
json.dump(stats,open("modeling/climate/l45b_temp2d.json","w"),indent=1)
print(json.dumps(stats,indent=1))
