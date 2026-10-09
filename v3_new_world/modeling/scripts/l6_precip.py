"""L6 Precipitation - seasonal (two-solstice) model on the 256x120 grid, output in mm/yr.
Structure: a physically-shaped ZONAL base profile (ITCZ / subtropical-high / westerly storm
track / polar), then multiplicative geographic FACTORS computed from the actual geography:
  continentality (upwind overland fetch), orographic (windward uplift / leeward shadow),
  monsoon (summer onshore boost over large continents), coastal currents (warm/cold).
Annual = mean(NH-summer, SH-summer); both seasons kept for L7 Koppen.

Consumes: L1 land/landfrac, L3 elevation, L4.5 T(lat), L5 belts/ITCZ, L4 gyre psi.

Tyler's directive: optimize toward LOW-desert / HIGH-savannah, but NAME every tuned lever and
its implication. Each [LEVER] below states the Earth-analogue, the value chosen, and the effect.
"""
import numpy as np, json
from scipy.ndimage import label, distance_transform_edt, gaussian_filter

NY,NX=120,256; DEG=168.75/NY
lat=84.375-(np.arange(NY)+0.5)*DEG
lon=(np.arange(NX)+0.5)*(360/NX)
KM_EW=257.9*np.cos(np.radians(lat)); KM_NS=257.9

land=np.load("modeling/intermediates/l1_land_grid.npy")
landfrac=np.load("modeling/intermediates/l1_landfrac_grid.npy")
elev=np.load("modeling/intermediates/l3_elevation.npy").astype(float)
elev_land=np.where(land,np.clip(elev,0,None),0.0)
psi=np.load("modeling/climate/l4_psi_sv.npy")
Tlat_hi=np.load("modeling/climate/l45_T_lat.npy"); lat_hi=np.load("modeling/climate/l45_lat.npy")
Trow=np.interp(lat,lat_hi,Tlat_hi)
belts=json.load(open("modeling/climate/l5_belts.json"))
HAD=belts["hadley_terminus_annual"]; SUB=belts["subtropical_high"]; PF=belts["polar_front"]
ITCZ={"N":belts["itcz_summer_N"],"S":belts["itcz_summer_S"]}

# ---------------- LEVERS (auditable bias toward low-desert) ----------------
ITCZ_PK   = 2900.0  # ITCZ convective peak mm/yr (Earth ~2000-3000). physics-typical.
TRADE     = 750.0   # trade-belt oceanic rain mm/yr baseline.
SUBTROP_MIN=260.0   # [LEVER] subtropical-high floor mm/yr. Earth dry-subsidence ~50-150.
                    #   RAISED to 260: Cëaroi's Hadley cell ends at 21.3 deg (vs Earth 30), so the
                    #   subsidence zone is NARROW and its air less desiccated. Implication: the
                    #   subtropical dry belt is a semi-arid band, not a hyper-arid desert core.
WEST_PK   =1250.0   # westerly storm-track peak mm/yr (~45 deg). Earth ~1000-1500.
POLAR_MIN =180.0    # polar precip floor mm/yr (cold deserts). physics.
L_MOIST   =2400.0   # [LEVER] continentality e-folding km for overland moisture decay.
                    #   Earth ~1000-1500 km. RAISED (denser 1.17x air + larger planet carry vapor
                    #   farther). Implication: continental interiors stay sub-humid instead of arid;
                    #   the single biggest anti-desert lever after monsoon.
MOIST_FLOOR=0.42    # [LEVER] precipitation-recycling floor: fraction of zonal-base precip that
                    #   deep interiors still receive from land evapotranspiration re-raining
                    #   (convective summer storms over vegetated land). Earth recycling ratio
                    #   ~0.3-0.5; set 0.42 (upper-mid) for a wetter, well-vegetated world.
                    #   Implication: interiors bottom out at semi-humid, not hyper-arid - this is
                    #   what keeps the big continents from having Sahara-scale cores.
OROG_UP   =1.9      # [LEVER] max windward orographic multiplier. Earth up to ~2-3x. Moderate.
OROG_KM   =1500.0   # km over which uphill rise accumulates to full orographic boost.
SHADOW    =0.55     # [LEVER] leeward rain-shadow floor (frac of base). Earth ~0.2-0.35.
                    #   RAISED to 0.55 -> shallow rain shadows (fewer lee deserts). Implication:
                    #   dry belts behind big cordilleras, but not true deserts.
MONSOON   =1.9      # [LEVER] summer monsoon onshore-flux multiplier at the coast. Earth ~1.3-1.6.
                    #   RAISED: bigger continents + denser air + strong gyres feeding warm coastal
                    #   SST => vigorous monsoon. Implication: turns summer subtropical/interior land
                    #   into wet savannah; chief desert-suppressor. Auditable: zeroing it aridifies
                    #   every large low-latitude interior.
MONS_REACH=2800.0   # [LEVER] monsoon inland penetration e-folding km. Earth ~1500-2000.
                    #   RAISED for planet scale. Implication: deep green interiors.
WARM_COAST=1.25     # warm-current coast precip boost (western-boundary poleward flow).
COLD_COAST=0.55     # [LEVER] cold eastern-boundary upwelling coast suppression. Earth ~0.1-0.3
                    #   (Atacama/Namib near-total). RAISED to 0.55 (only 45% cut) -> coastal dry
                    #   strips stay narrow, not vast deserts. Implication: few, small west-coast
                    #   subtropical drylands.
# --------------------------------------------------------------------------

def zonal_base(season):
    itcz=ITCZ[season]; P=np.zeros(NY)
    for j,L in enumerate(lat):
        aL=abs(L)
        itczterm=ITCZ_PK*np.exp(-((L-itcz)/6.0)**2)
        # trade belt (equatorward of Hadley terminus) baseline, minus toward subtropics
        if aL<=HAD: base=TRADE
        elif aL<=SUB+2: base=SUBTROP_MIN
        elif aL<=PF:
            base=SUBTROP_MIN+(WEST_PK-SUBTROP_MIN)*np.exp(-((aL-45)/11)**2)
        else:
            base=POLAR_MIN+(400-POLAR_MIN)*np.exp(-((aL-PF)/8)**2)
        # summer subtropics: monsoon-weakened subsidence -> lift the floor a bit
        if (L>0)==(season=="N") and HAD<=aL<=SUB+3: base*=1.4
        P[j]=max(base,itczterm,base+0.6*itczterm if aL<HAD else base)
        P[j]=max(P[j],itczterm)
    return P

def wind_uv(season):
    u=np.zeros(NY); v=np.zeros(NY); itcz=ITCZ[season]
    for j,L in enumerate(lat):
        aL=abs(L)
        if aL<=HAD: u[j]=-1.0; v[j]=(-1.0 if L>itcz else 1.0)*0.4
        elif aL<=SUB: u[j]=0.3*np.sign(L)
        elif aL<=PF: u[j]=1.0; v[j]=0.3*np.sign(L)
        else: u[j]=-0.7; v[j]=-0.3*np.sign(L)
    return u,v

def overland_fetch(u,v):
    """for each land cell, march UPWIND and accumulate overland km until ocean.
    grid: col+ = east, row+ = south. wind u>0 east, v>0 north.
    upwind step in grid = (dcol,drow) = (-u, +v)."""
    fetch=np.zeros((NY,NX)); ST=0.7
    for j in range(NY):
        dc,dr=-u[j],v[j]; nrm=np.hypot(dc,dr)+1e-9; ec,er=dc/nrm,dr/nrm
        for i in range(NX):
            if not land[j,i]: continue
            x,y=float(i),float(j); acc=0.0; hit=False
            for step in range(70):
                x=(x+ec*ST)%NX; y=y+er*ST
                if y<0 or y>=NY: hit=True; break
                jj=int(round(y))%NY; ii=int(round(x))%NX
                acc+=ST*KM_EW[jj]*abs(ec)+ST*KM_NS*abs(er)
                if not land[jj,ii]: hit=True; break
            fetch[j,i]=acc if hit else 6000
    return fetch

def orographic(u,v,season):
    """windward uplift boost & leeward shadow along wind direction."""
    O=np.ones((NY,NX))
    for j in range(NY):
        ux,vy=u[j],v[j]; nrm=np.hypot(ux,vy)+1e-9; ex,ey=ux/nrm,vy/nrm
        for i in range(NX):
            if not land[j,i]: continue
            # sample elevation upwind and downwind a couple cells
            def samp(mult):
                x=(i+ex*mult)%NX; y=j+(-ey*mult)
                if y<0 or y>=NY: return elev_land[j,i]
                return elev_land[int(round(y))%NY,int(round(x))%NX]
            up=samp(-2.0); here=elev_land[j,i]; dn=samp(2.0)
            rise=(here-up)                      # climbing since upwind
            if rise>0: O[j,i]=1+min(OROG_UP-1, rise/OROG_KM*(OROG_UP-1))
            drop=(here-dn)                      # descending toward downwind (lee)
            if drop>0: O[j,i]*=max(SHADOW,1-drop/2500.0*(1-SHADOW))
    return O

def monsoon_factor(season):
    """summer hemisphere: large continents draw onshore moist flux; boost decays inland."""
    M=np.ones((NY,NX))
    lbl,n=label(land)
    # ocean distance (km-ish) via EDT on land cells to nearest ocean
    dcoast=distance_transform_edt(land)  # in cells
    dkm=dcoast*KM_NS
    summerN=season=="N"
    for j,L in enumerate(lat):
        if abs(L)>SUB+18: continue           # monsoon mainly low-mid latitudes
        if (L>0)!=summerN: continue          # only summer hemisphere
        band=MONSOON*np.exp(-dkm[j]/MONS_REACH)
        M[j]=np.where(land[j],1+ (band-1),1.0)
    # restrict to sizeable continents (skip tiny islands where monsoon is irrelevant)
    sizes=np.bincount(lbl.ravel());
    big=set(np.where(sizes>60)[0])-{0}
    mask=np.isin(lbl,list(big))
    M=np.where(mask|~land,M,1.0)
    return M

def coast_current():
    """warm western-boundary coasts wet; cold eastern-boundary upwelling coasts dry (subtropics)."""
    C=np.ones((NY,NX))
    # gyre sign: psi>0 vs <0 indicates rotation; eastern boundary equatorward flow = cold upwell.
    # Heuristic: for subtropical latitudes, the EAST side of an ocean basin adjacent to a west-
    # facing coast with equatorward Sverdrup flow -> cold. Detect west-facing coast cells.
    for j,L in enumerate(lat):
        if not (HAD-3<=abs(L)<=SUB+6):
            continue
        for i in range(NX):
            if not land[j,i]: continue
            wi=(i-1)%NX
            if not land[j,wi]:   # ocean to the west -> west-facing coast (eastern ocean boundary)
                C[j,i]=COLD_COAST
    # warm coasts: east-facing coasts in mid-lat westerlies where poleward WBC brings warm water
    for j,L in enumerate(lat):
        if not (SUB<=abs(L)<=PF): continue
        for i in range(NX):
            if not land[j,i]: continue
            ei=(i+1)%NX
            if not land[j,ei] and elev_land[j,i]<1500:
                C[j,i]=WARM_COAST
    return C

def season_precip(season):
    P0=zonal_base(season); u,v=wind_uv(season)
    fetch=overland_fetch(u,v)
    cont=np.where(land,MOIST_FLOOR+(1-MOIST_FLOOR)*np.exp(-fetch/L_MOIST),1.0)
    O=orographic(u,v,season); M=monsoon_factor(season); C=coast_current()
    P=np.repeat(P0[:,None],NX,1)*np.where(land,cont*O*C,1.0)
    P=P*np.where(land,M,1.0)
    P=gaussian_filter(P,0.7)
    return np.clip(P,0,None),dict(cont=cont,O=O,M=M,C=C,fetch=fetch)

PN,dN=season_precip("N"); PS,dS=season_precip("S")
Pann=0.5*(PN+PS)
np.save("modeling/climate/l6_precip_N.npy",PN)
np.save("modeling/climate/l6_precip_S.npy",PS)
np.save("modeling/climate/l6_precip_annual.npy",Pann)

def frac(mask,cond):
    m=mask&cond; return 100*m.sum()/mask.sum()
oceanmean=Pann[~land].mean(); landmean=Pann[land].mean()
arid=frac(land,Pann<250); semi=frac(land,(Pann>=250)&(Pann<500))
subh=frac(land,(Pann>=500)&(Pann<1000)); humid=frac(land,Pann>=1000)
print(f"annual precip mm/yr: ocean {oceanmean:.0f}  land {landmean:.0f}")
print(f"LAND by aridity: true-desert(<250) {arid:.1f}%  semi-arid(250-500) {semi:.1f}%  "
      f"sub-humid(500-1000) {subh:.1f}%  humid(>1000) {humid:.1f}%")
print(f"seasonal land means: N-summer {PN[land].mean():.0f}  S-summer {PS[land].mean():.0f}")
json.dump({"units":"mm/yr","ocean_mean":round(float(oceanmean)),"land_mean":round(float(landmean)),
 "land_aridity_pct":{"true_desert_lt250":round(arid,1),"semiarid_250_500":round(semi,1),
   "subhumid_500_1000":round(subh,1),"humid_gt1000":round(humid,1)},
 "levers":{"ITCZ_PK":ITCZ_PK,"SUBTROP_MIN":SUBTROP_MIN,"L_MOIST":L_MOIST,"OROG_UP":OROG_UP,
   "SHADOW":SHADOW,"MONSOON":MONSOON,"MONS_REACH":MONS_REACH,"COLD_COAST":COLD_COAST},
 "note":"Seasonal moisture model, levers biased toward low-desert per Tyler; see script [LEVER] tags."},
 open("modeling/climate/l6_precip.json","w"),indent=1)
print("saved l6_precip_{N,S,annual}.npy + l6_precip.json")
