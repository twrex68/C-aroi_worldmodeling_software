"""L4.5c - 2D temperature with LATITUDE-DEPENDENT heat transport D(x): weaker in the deep
tropics (keeps tropical heat in -> warmer equator -> rainforest) and strong at mid-latitudes
(preserves the warm interiors/comfortable band from L4.5b). Tyler: add rainforest, allow desert
to ~3%, don't change the rest. Then lapse + maritime as in L4.5b. Mean held at 13.9."""
import numpy as np, json, sys
from scipy.ndimage import distance_transform_edt
DTROP=float(sys.argv[1]) if len(sys.argv)>1 else 0.42
DMID =float(sys.argv[2]) if len(sys.argv)>2 else 0.88
MEAN =float(sys.argv[3]) if len(sys.argv)>3 else 13.9
n=181; x=np.linspace(-1+1e-6,1-1e-6,n); latE=np.degrees(np.arcsin(x)); dxx=x[1]-x[0]
def ai(o):
    o=np.radians(o); phi=np.arcsin(x); days=np.linspace(0,2*np.pi,240); S=np.zeros(n)
    for d in days:
        dec=np.arcsin(np.sin(o)*np.sin(d)); cosH=-np.tan(phi)*np.tan(dec)
        H=np.arccos(np.clip(cosH,-1,1)); S+=H*np.sin(phi)*np.sin(dec)+np.cos(phi)*np.cos(dec)*np.sin(H)
    S/=len(days); S=np.clip(S,0,None); S/=S.mean(); return S
Sc=ai(24.0); S0=1361.2*0.958/4; B=2.09; A0=0.29; AICE=0.50; T0=-2.0; W=5.0
aL=np.abs(latE); Dx=np.where(aL<15,DTROP,np.where(aL>35,DMID,DTROP+(DMID-DTROP)*(aL-15)/20))
def solve(al,A):
    Sab=S0*Sc*(1-al); M=np.zeros((n,n)); b=Sab-A
    for i in range(1,n-1):
        xm=(x[i]+x[i-1])/2; xp=(x[i]+x[i+1])/2; cm=1-xm**2; cp=1-xp**2
        Dm=(Dx[i]+Dx[i-1])/2; Dp=(Dx[i]+Dx[i+1])/2
        M[i,i]=B+(Dp*cp+Dm*cm)/dxx**2; M[i,i-1]=-Dm*cm/dxx**2; M[i,i+1]=-Dp*cp/dxx**2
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
lo,hi=175.,235.
for _ in range(48):
    A=(lo+hi)/2
    if run(A).mean()>MEAN: lo=A
    else: hi=A
A=(lo+hi)/2; Tlat=run(A)
NY,NX=120,256; lat=84.375-(np.arange(NY)+0.5)*(168.75/NY)
land=np.load("modeling/intermediates/l1_land_grid.npy")
elev=np.load("modeling/intermediates/l3_elevation.npy").astype(float); el=np.where(land,np.clip(elev,0,None),0.0)
pg=np.load("modeling/intermediates/polnaria_grid_mask.npy")
dcell=distance_transform_edt(land); dkm=dcell*257.9
hi_w=np.clip((np.abs(lat)-40)/20,0,1)[:,None]
maritime=np.where(land&~pg,5.0*hi_w*np.exp(-dkm/600.0),0.0)
Trow=np.interp(lat,latE,Tlat)
T2=np.repeat(Trow[:,None],NX,1)-6.5/1000.0*el+maritime
np.save("modeling/climate/l45b_T2d.npy",T2); np.save("modeling/climate/l45b_Tlat.npy",Trow)
json.dump({"Dtrop":DTROP,"Dmid":DMID,"mean":round(float(Tlat.mean()),2),"A":round(float(A),2),
 "equator":round(float(Tlat[n//2]),2),"T20":round(float(np.interp(20,latE,Tlat)),2),
 "T50":round(float(np.interp(50,latE,Tlat)),2),"pole":round(float(Tlat[-1]),2),
 "polnaria_meanT":round(float(T2[pg].mean()),1),"polnaria_frozen_pct":round(100*float((T2[pg]<-2).mean()),0),
 "note":"lat-dependent D: warm tropics + preserved mid/high lat; lapse+maritime; Polnaria excluded from maritime"},
 open("modeling/climate/l45c_temp2d.json","w"),indent=1)
print(f"Dtrop={DTROP} Dmid={DMID} mean={Tlat.mean():.2f} eq={Tlat[n//2]:.1f} pole={Tlat[-1]:.1f} Poln frozen={100*float((T2[pg]<-2).mean()):.0f}%")
