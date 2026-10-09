import numpy as np
exec(open('ebm_v13.py').read().split('lat=np.degrees')[0])
lat=np.degrees(np.arcsin(np.linspace(-1,1,361)))
SIG=5.670374419e-8; S_EARTH=1361.2; B=2.09; ALB=0.31506; OBL=21.0; ECC=0.0167
def run(L,g,D,alb=ALB,label=""):
    S0=S_EARTH*L/1.52**2; absorbed=S0/4*(1-alb)
    Ts=(g*absorbed/SIG)**0.25; Tbar=Ts-273.15
    A=absorbed-B*Tbar
    T,S,gm=solve_ebm(S0,alb,A,B,D,lat,OBL,ECC)
    trop=np.abs(lat)<=23.5; eq=np.argmin(abs(lat))
    iso=np.nan
    for i in range(len(lat)//2,len(lat)-1):
        if T[i]>=0>T[i+1]:
            iso=lat[i]+(0-T[i])*(lat[i+1]-lat[i])/(T[i+1]-T[i]); break
    return dict(label=label,S0=S0,Sx=S0/S_EARTH,A=A,g=g,gm=gm,trop=float(T[trop].mean()),
                eq=float(T[eq]),pole=float(T[-1]),iso=iso,T=T)
print("%-34s %8s %7s %8s %8s %8s %8s %8s"%("regime","S0/S_E","A_OLR","global","tropics","equator","pole","0C lat"))
rows=[]
for D in (0.63,0.7581):
    print("--- D = %.4f ---"%D)
    r=run(2.310,1.658,D,label="RETIRED  F3V L=2.310 g=1.658"); rows.append(r)
    print("%-34s %8.4f %7.2f %8.2f %8.2f %8.2f %8.2f %8.1f"%(r['label'],r['Sx'],r['A'],r['gm'],r['trop'],r['eq'],r['pole'],r['iso']))
    r=run(2.215,1.05*1.653,D,label="NEW      F5.6V L=2.215 g=1.736"); rows.append(r)
    print("%-34s %8.4f %7.2f %8.2f %8.2f %8.2f %8.2f %8.1f"%(r['label'],r['Sx'],r['A'],r['gm'],r['trop'],r['eq'],r['pole'],r['iso']))
# ice-line detail on the new regime at D=0.63
r=rows[1]
print("\n=== NEW REGIME, D=0.63 — temperature by latitude (annual mean) ===")
for la in [0,10,20,30,40,45,50,55,60,65,70,75,80,90]:
    i=np.argmin(abs(lat-la)); print("   %3d N : %7.2f C"%(la,r['T'][i]))
print("\n0 C isotherm : %.1f deg   (retired regime: %.1f deg)"%(rows[1]['iso'],rows[0]['iso']))
print("prior L3 drawn ice belt: 39.9-46.3 N / 41.0-48.3 S")
