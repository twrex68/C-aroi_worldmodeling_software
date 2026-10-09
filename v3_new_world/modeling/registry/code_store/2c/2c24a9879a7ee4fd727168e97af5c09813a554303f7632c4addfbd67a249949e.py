import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
n=181; x=np.linspace(-1+1e-6,1-1e-6,n); lat=np.degrees(np.arcsin(x)); dx=x[1]-x[0]
def annual_insol(obl_deg):
    obl=np.radians(obl_deg); phi=np.arcsin(x); days=np.linspace(0,2*np.pi,240); S=np.zeros(n)
    for d in days:
        dec=np.arcsin(np.sin(obl)*np.sin(d)); cosH=-np.tan(phi)*np.tan(dec)
        H=np.arccos(np.clip(cosH,-1,1)); S+=H*np.sin(phi)*np.sin(dec)+np.cos(phi)*np.cos(dec)*np.sin(H)
    S/=len(days); S=np.clip(S,0,None); S/=S.mean(); return S
def solve(S,S0,al,A,B,D):
    Sabs=S0*S*(1-al); M=np.zeros((n,n)); b=Sabs-A
    for i in range(1,n-1):
        xm=(x[i]+x[i-1])/2; xp=(x[i]+x[i+1])/2; cm=1-xm**2; cp=1-xp**2
        M[i,i]=B+D*(cm+cp)/dx**2; M[i,i-1]=-D*cm/dx**2; M[i,i+1]=-D*cp/dx**2
    M[0,0]=1;M[0,1]=-1;b[0]=0; M[-1,-1]=1;M[-1,-2]=-1;b[-1]=0
    return np.linalg.solve(M,b)
Se=annual_insol(23.44); Sc=annual_insol(24.0)
Te=solve(Se,1361.2/4,0.30,208.0,2.09,0.65)
fig,ax=plt.subplots(1,2,figsize=(13,6))
ax[0].plot(Te,lat,color='0.5',lw=2,label=f"Earth calib ({Te.mean():.1f}°C)")
Tc=solve(Sc,1361.2*0.958/4,0.30,200.0,2.09,0.812)
ax[0].plot(Tc,lat,color='C0',lw=2.5,label=f"Cëaroi D=0.81 ({Tc.mean():.1f}°C)")
ax[0].axvline(0,color='c',ls=':'); ax[0].axhline(0,color='k',lw=.3)
ax[0].set_ylabel("latitude"); ax[0].set_xlabel("annual-mean T (°C)")
ax[0].set_title("Cëaroi v3 EBM vs Earth"); ax[0].legend(); ax[0].grid(alpha=.3)
cols={0.65:'C3',0.72:'C1',0.812:'C0'}
lbls={0.65:'D=0.65  Earth-like transport',0.72:'D=0.72  +10% gyres',0.812:'D=0.81  +25% gyres'}
for D in [0.65,0.72,0.812]:
    T=solve(Sc,1361.2*0.958/4,0.30,200.0,2.09,D)
    po=T[-1]; ax[1].plot(T,lat,color=cols[D],lw=2,label=f"{lbls[D]}  → pole {po:.1f}°C")
ax[1].axvline(0,color='c',ls=':'); ax[1].axhline(0,color='k',lw=.3)
ax[1].axhspan(60,84.375,color='b',alpha=.06); ax[1].axhspan(-84.375,-60,color='b',alpha=.06)
ax[1].text(-14,72,"polar zone\n(Polnaria)",fontsize=8,color='navy')
ax[1].set_xlabel("annual-mean T (°C)"); ax[1].set_title("Cëaroi: ocean heat transport controls the poles\n(mean fixed 13.9°C; simple EBM has no ice-albedo, so real poles run colder)")
ax[1].legend(fontsize=8,loc='lower right'); ax[1].grid(alpha=.3)
plt.tight_layout(); plt.savefig("/tmp/l45_ebm.png",dpi=110); print("saved")
