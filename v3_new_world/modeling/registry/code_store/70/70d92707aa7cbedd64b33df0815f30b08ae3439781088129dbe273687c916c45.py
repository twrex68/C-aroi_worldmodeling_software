"""B1 finalize: droplet deposition can stack sediment above the relief ceiling, so clamp the eroded field to the
regional ceiling (author bands: 8,424 m; 2,950 m north of 55N on LP), then write the canonical per-continent
elevation cont_elev_<slug>_rf1.npy with a _meta sidecar. args: SLUG ERODED_NPY"""
import sys, json, numpy as np
SL,F=sys.argv[1],sys.argv[2]; D="intermediates/rf1"; B=f"{D}/b1"
h=np.load(F); z=np.load(f"{D}/{SL}_rf1_masks.npz"); LAND=z["land"]; H,W=h.shape
reg=json.load(open("intermediates/registration_all.json"))[SL]
latspan=abs(reg["lat_deg"][1]-reg["lat_deg"][0]); lat=(reg["lat_deg"][1]-(np.arange(H)/H)*latspan).astype(np.float32)[:,None]
CEILV=8424.0 if SL not in ("maris","sironia","kal_torith") else 2950.0
if SL=="arisca_ulthwain": CEILV=4640.0
CEIL=(np.where(np.repeat(lat,W,1)>55,2950.0,CEILV) if SL=="lp" else np.full((H,W),CEILV)).astype(np.float32)
over=int((h>CEIL).sum())
h=np.minimum(h,CEIL).astype(np.float32)          # the ceiling binds everywhere, including sediment dumped by droplets
h[~LAND]=0.0                                     # sea cells carry no elevation here; bathymetry is built in Phase C
np.save(f"{D}/cont_elev_{SL}_rf1.npy",h)
meta=(f"L3/B1 v1 native elevation {SL} {H}x{W}: base l3_continent_rf1.py (plains/crests/lone-by-size/apron/cliffs/"
      f"dissection/pass saddles 0.35/Riftlands+Sil) -> l3_fluvial_rf1.py stream-power K=200 x8 with per-cell regime "
      f"(70/25/5 A_crit 400/120/40 km2, D 0.18/0.18/0.09) + droplet texture 1.5/px brush 3; ceiling clamp fixed "
      f"{over} cells; land mean {h[LAND].mean():.0f} m max {h.max():.0f} m")
json.dump({"_meta":meta,"clamped_cells":over},open(f"{D}/cont_elev_{SL}_rf1_meta.json","w"),indent=1)
print(meta)
