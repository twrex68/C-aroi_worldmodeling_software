"""ebm_v13.py -- 1-D annual-mean energy balance for Cearoi on the NEW F5.6V star block.

Earth is calibrated FIRST as a sanity check (skill's procedure), then Cearoi.
Annual-mean insolation is integrated numerically over the orbit rather than taken from a
Legendre approximation, so obliquity (21 deg) and eccentricity (0.0167) are exact.
"""
import numpy as np
SIG=5.670374419e-8; S_EARTH=1361.2

def annual_insolation(lat_deg, obliq_deg, ecc, n_orbit=2000):
    """Annual-mean daily insolation at each latitude, normalised to S0=1 at TOA."""
    phi=np.radians(lat_deg)[:,None]
    # true anomaly stepped uniformly in TIME via Kepler
    M=np.linspace(0,2*np.pi,n_orbit,endpoint=False)
    E=M.copy()
    for _ in range(60): E=E-(E-ecc*np.sin(E)-M)/(1-ecc*np.cos(E))
    nu=2*np.arctan2(np.sqrt(1+ecc)*np.sin(E/2),np.sqrt(1-ecc)*np.cos(E/2))
    r=(1-ecc**2)/(1+ecc*np.cos(nu))
    lam=nu                                  # solar longitude from perihelion
    dec=np.arcsin(np.sin(np.radians(obliq_deg))*np.sin(lam))[None,:]
    d2=(1.0/r**2)[None,:]
    x=-np.tan(phi)*np.tan(dec)
    H0=np.arccos(np.clip(x,-1,1))
    q=(1/np.pi)*d2*(H0*np.sin(phi)*np.sin(dec)+np.cos(phi)*np.cos(dec)*np.sin(H0))
    return q.mean(1)

def solve_ebm(S0, alb, A, B, D, lat, obliq, ecc):
    """Solve S(x)(1-a) = A + B T - D d/dx[(1-x^2) dT/dx] on a uniform-x grid."""
    x=np.sin(np.radians(lat)); n=len(x)
    S=S0*annual_insolation(lat,obliq,ecc)
    M=np.zeros((n,n)); rhs=S*(1-alb)-A
    dx=x[1]-x[0]
    for i in range(n):
        M[i,i]+=B
        if 0<i<n-1:
            xp=(x[i]+x[i+1])/2; xm=(x[i]+x[i-1])/2
            cp=D*(1-xp**2)/dx**2; cm=D*(1-xm**2)/dx**2
            M[i,i]+=cp+cm; M[i,i+1]-=cp; M[i,i-1]-=cm
    # zero-flux at the poles (natural BC: (1-x^2)=0 there)
    for i in (0,n-1):
        j=1 if i==0 else n-2
        xh=(x[i]+x[j])/2; c=D*(1-xh**2)/dx**2
        M[i,i]+=c; M[i,j]-=c
    T=np.linalg.solve(M,rhs)
    # grid is uniform in x = sin(lat), so dA is proportional to dx: area mean is a plain mean
    return T,S,float(T.mean())

def report(name,T,lat,gm):
    trop=np.abs(lat)<=23.5
    eq=np.argmin(np.abs(lat))
    iso=np.nan
    for i in range(len(lat)//2,len(lat)-1):
        if T[i]>=0>T[i+1]:
            iso=lat[i]+(0-T[i])*(lat[i+1]-lat[i])/(T[i+1]-T[i]); break
    print("  %-9s global %6.2f C | tropical %6.2f | equator %6.2f | pole %7.2f | 0C isotherm %5.1f deg"
          %(name,gm,float(T[trop].mean()),T[eq],T[-1],iso))
    return iso

lat=np.degrees(np.arcsin(np.linspace(-1,1,181)))
print("=== EARTH calibration (skill: D=0.630, A=205.5, B=2.09, alb=0.30) ===")
T,S,gm=solve_ebm(S_EARTH,0.30,205.5,2.09,0.630,lat,23.44,0.0167)
report("earth",T,lat,gm)
print("  expected: global 14.90 | tropical 22.49 | equator 24.09 | pole -3.34 | isotherm 65.7")

# ---- retune (A,D) so the exact-insolation model reproduces the skill's Earth benchmark ----
from scipy.optimize import fmin
def earth_err(p):
    A,D=p
    T,S,gm=solve_ebm(S_EARTH,0.30,A,2.09,D,lat,23.44,0.0167)
    return (gm-14.90)**2 + (T[-1]-(-3.34))**2 + (T[np.argmin(abs(lat))]-24.09)**2
A_E,D_E=fmin(earth_err,[205.5,0.630],disp=False)
print("\n  retuned to the benchmark: A=%.2f  D=%.4f"%(A_E,D_E))
T,S,gm=solve_ebm(S_EARTH,0.30,A_E,2.09,D_E,lat,23.44,0.0167)
report("earth*",T,lat,gm)

# ================= CEAROI, new F5.6V star block =================
L=2.215; d=1.52; ALB=0.31506; OBL=21.0; ECC=0.0167
S0=S_EARTH*L/d**2
Sbar=S0/4.0; absorbed=Sbar*(1-ALB)
Teff=(absorbed/SIG)**0.25
print("\n=== CEAROI on the new star (F5.6V, L=2.215 Lsol, 1.52 AU, obliquity 21) ===")
print("  S0 = %.1f W/m2 = %.4f x Earth   (previous canon: 1361.2 = 1.000x)"%(S0,S0/S_EARTH))
print("  absorbed %.1f W/m2   T_eff %.2f K = %.2f C"%(absorbed,Teff,Teff-273.15))
print("\n  readings of 'Greenhouse Effect 1.05':")
for nm,g in [("(i)  g = 1.05 absolute (flux ratio)",1.05),
             ("(ii) g = 1.05 x Earth's 1.653",1.05*1.653),
             ("(iii) T_s = 1.05 x T_eff",None)]:
    if g is None: Ts=Teff*1.05
    else: Ts=(g*absorbed/SIG)**0.25
    print("      %-38s -> global mean %7.2f C"%(nm,Ts-273.15))
print("      canon target: 14.20 C")
