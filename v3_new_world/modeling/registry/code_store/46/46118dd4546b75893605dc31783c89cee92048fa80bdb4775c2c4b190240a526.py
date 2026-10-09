"""Fix ACC estimate via wind-momentum balance + form-drag braking (skill method)."""
import numpy as np, json
CY,CX=120,256
elev=np.load("modeling/intermediates/l3_elevation.npy"); OCEAN=elev<0
tau_x=np.load("modeling/climate/l5_tau_x.npy")
lat=np.linspace(84.375,-84.375,CY)
a=10.509e6; rho=1027.0
band=(lat<-54)&(lat>-73)                 # southern circumpolar band
lf=(1-OCEAN[band].mean(1))               # land fraction per lat row in band
lf_mean=lf.mean()
k,n=0.13,6; w=1/(1+(lf_mean/k)**n)       # form-drag weight: 1=open(weak brake),0=blocked(strong)
# wind momentum input over band (per unit length of channel) = mean tau_x
tau_band=np.abs(tau_x[band]).mean()
# channel zonal length at ~63S
L=2*np.pi*a*np.cos(np.radians(63))
# Munk/Stommel scaling: T ~ tau*L/(rho*r_eff); r_eff larger when braked. Use Earth calibration:
# Earth ACC 137 Sv at tau~0.15, L_E=2pi*6.371e6*cos(60)=2.0e7, drake brake. Scale by planet.
L_E=2*np.pi*6.371e6*np.cos(np.radians(60))
scale=(tau_band/0.15)*(L/L_E)            # stronger wind & longer channel -> bigger
T_unbraked=137*scale                     # if as open as Earth's ACC latitude
# braking: Cëaroi channel land fraction lf_mean; Earth Drake ~ heavily open too. Apply form-drag:
# more land fraction -> more brake -> lower T. Earth ACC already braked by Drake/Kerguelen etc.
T_braked=T_unbraked*(0.45+0.55*w)*(1-0.5*lf_mean)   # partial obstruction reduces further
print(f"circumpolar band {lat[band].max():.0f}..{lat[band].min():.0f}N | land frac {lf_mean:.2f} | form-drag w {w:.2f}")
print(f"tau_band {tau_band:.3f} N/m2 | channel L {L/1e6:.0f} Mm ({L/L_E:.2f}x Earth)")
print(f"unbraked-scale ~{T_unbraked:.0f} Sv | BRAKED ACC ~{T_braked:.0f} Sv (Earth 137)")
s=json.load(open("modeling/climate/l4_summary.json"))
s["acc_braked_Sv"]=round(float(T_braked)); s["acc_unbraked_scale_Sv"]=round(float(T_unbraked))
s["acc_land_frac"]=round(float(lf_mean),3); s["acc_formdrag_w"]=round(float(w),3)
s["acc_note"]="first-pass wind-momentum estimate; braked by Polnaria+continent tips; thermally isolates Polnaria. Precise value needs full momentum cross-check."
json.dump(s,open("modeling/climate/l4_summary.json","w"),indent=1)
print("updated l4_summary.json")
