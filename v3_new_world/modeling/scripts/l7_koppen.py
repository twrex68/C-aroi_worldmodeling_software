"""L7 Koppen-Geiger classification on the 256x120 grid.
Inputs: L4.5b annual-mean 2D temperature, L6 seasonal precip (N/S summer), L1 land, L3 elevation.
Derives seasonal temperature (warmest/coldest month) from an insolation x continentality amplitude
(scaled 1.2x for the 620-day year -> longer seasons -> larger swings), then applies standard
Koppen thresholds. Reports zone fractions and the habitability-relevant summary.
"""
import numpy as np, json
from scipy.ndimage import distance_transform_edt
NY,NX=120,256; lat=84.375-(np.arange(NY)+0.5)*(168.75/NY); lon=(np.arange(NX)+0.5)*(360/NX)
land=np.load("modeling/intermediates/l1_land_grid.npy")
Tann=np.load("modeling/climate/l45b_T2d.npy")
PN=np.load("modeling/climate/l6_precip_N.npy"); PS=np.load("modeling/climate/l6_precip_S.npy")
Pann=np.load("modeling/climate/l6_precip_annual.npy")
elev=np.load("modeling/intermediates/l3_elevation.npy").astype(float)

# ---- seasonal temperature amplitude (half-range: Twarm=Tann+Ah, Tcold=Tann-Ah) ----
dcell=distance_transform_edt(land); dkm=dcell*257.9
cont=np.where(land,0.6+1.3*(1-np.exp(-dkm/900.0)),0.24)      # ocean 0.24, coast 0.6 -> interior 1.9
# seasonal base amplitude: SMALL in the tropics (sun stays high), ramps up past ~12deg.
# slope 0.20 so mid-lat amplitude matches the prior run (no C->D drift) while tropics stay low.
f_lat=1.2+0.20*np.clip(np.abs(lat)-12,0,None)                # <12deg:1.2 -> 45deg:7.8 -> 84deg:15.6
YEAR=1.2                                                      # 620-day year amplification
Ah=(f_lat[:,None]*cont)*YEAR
Twarm=Tann+Ah; Tcold=Tann-Ah

# ---- summer/winter precip per hemisphere (high-sun season) ----
north=(lat>=0)[:,None]&np.ones((NY,NX),bool)
Psummer=np.where(north,PN,PS); Pwinter=np.where(north,PS,PN)
# fraction of precip in summer half-year
fsum=Psummer/np.maximum(Psummer+Pwinter,1e-6)

# ---- Koppen aridity threshold (mm/yr): 20*T + offset ----
# offset 280 if >=70% precip in high-sun half, 0 if <=30% (winter-conc), else 140
off=np.where(fsum>=0.70,280.0,np.where(fsum<=0.30,0.0,140.0))
Pth=20.0*Tann+off

# ---- classify ----
K=np.full((NY,NX),-1,dtype=int)   # code index
NAMES=["Af","Am","Aw","BWh","BWk","BSh","BSk","Cfa","Cfb","Cfc","Csa","Csb","Cwa","Cwb",
       "Dfa","Dfb","Dfc","Dfd","Dwb","Dwc","ET","EF"]
IX={n:i for i,n in enumerate(NAMES)}
for j in range(NY):
    for i in range(NX):
        if not land[j,i]: continue
        T=Tann[j,i]; tw=Twarm[j,i]; tc=Tcold[j,i]; P=Pann[j,i]
        ps=Psummer[j,i]; pw=Pwinter[j,i]; pth=Pth[j,i]
        # B (arid) - overrides, needs P below threshold
        if P<pth:
            hot = T>=18
            if P<0.5*pth: K[j,i]=IX["BWh"] if hot else IX["BWk"]
            else:         K[j,i]=IX["BSh"] if hot else IX["BSk"]
            continue
        if tw<10:                                  # E polar
            K[j,i]=IX["EF"] if tw<0 else IX["ET"]; continue
        if tc>=18:                                 # A tropical
            pdry=Pann[j,i]  # use driest-month proxy via seasonal split
            drymon=min(ps,pw)/ (155/ (365/12))     # rough monthly of drier half
            if min(ps,pw)/6 >= 60: K[j,i]=IX["Af"]
            elif P >= 25*(100-min(ps,pw)/6): K[j,i]=IX["Am"]
            else: K[j,i]=IX["Aw"]
            continue
        # seasonal precip regime for C/D
        s = "w" if pw>0 and ps/max(pw,1e-6)>=1.4 else ("s" if ps>0 and pw/max(ps,1e-6)>=1.4 and ps<40*6 else "f")
        if tc>=-3:                                 # C temperate
            if s=="s": K[j,i]=IX["Csa"] if tw>=22 else IX["Csb"]
            elif s=="w": K[j,i]=IX["Cwa"] if tw>=22 else IX["Cwb"]
            else: K[j,i]=IX["Cfa"] if tw>=22 else (IX["Cfb"] if tw>=10 else IX["Cfc"])
        else:                                      # D continental
            if tc<-38: K[j,i]=IX["Dfd"] if s!="w" else IX["Dwc"]
            elif s=="w": K[j,i]=IX["Dwb"] if tw>=22 else IX["Dwc"]
            else:
                K[j,i]=IX["Dfa"] if tw>=22 else (IX["Dfb"] if tw>=10 else IX["Dfc"])

np.save("modeling/climate/l7_koppen.npy",K)
# ---- report ----
def pct(mask): return round(100*mask.sum()/land.sum(),1)
counts={NAMES[k]:int((K==k).sum()) for k in range(len(NAMES)) if (K==k).sum()>0}
grp={}
for n,c in counts.items():
    g=n[0]; grp[g]=grp.get(g,0)+c
tot=land.sum()
summary={
 "groups_pct":{g:round(100*c/tot,1) for g,c in sorted(grp.items())},
 "arid_total_pct":round(100*sum(c for n,c in counts.items() if n[0]=="B")/tot,1),
 "true_desert_BW_pct":round(100*sum(c for n,c in counts.items() if n.startswith("BW"))/tot,1),
 "hot_desert_BWh_pct":round(100*counts.get("BWh",0)/tot,1),
 "steppe_BS_pct":round(100*sum(c for n,c in counts.items() if n.startswith("BS"))/tot,1),
 "tropical_A_pct":round(100*sum(c for n,c in counts.items() if n[0]=="A")/tot,1),
 "temperate_C_pct":round(100*sum(c for n,c in counts.items() if n[0]=="C")/tot,1),
 "continental_D_pct":round(100*sum(c for n,c in counts.items() if n[0]=="D")/tot,1),
 "polar_E_pct":round(100*sum(c for n,c in counts.items() if n[0]=="E")/tot,1),
 "counts":counts}
json.dump(summary,open("modeling/climate/l7_koppen.json","w"),indent=1)
print(json.dumps(summary["groups_pct"],indent=1))
print("arid total %:",summary["arid_total_pct"],"| true desert BW:",summary["true_desert_BW_pct"],
      "(hot BWh",summary["hot_desert_BWh_pct"],") | steppe BS:",summary["steppe_BS_pct"])
print("A",summary["tropical_A_pct"],"C",summary["temperate_C_pct"],"D",summary["continental_D_pct"],"E",summary["polar_E_pct"])
print("types:",{k:v for k,v in sorted(counts.items(),key=lambda t:-t[1])})
