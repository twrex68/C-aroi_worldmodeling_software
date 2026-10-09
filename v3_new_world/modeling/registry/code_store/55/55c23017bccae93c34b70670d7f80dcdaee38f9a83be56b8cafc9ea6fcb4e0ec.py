"""B1 finalize, build v6. Clamp the eroded field to the regional ceiling (author bands: 8,424 m;
2,950 m north of 55N on LP), apply the R-B1-10 sub-sea-level pit fill, zero the sea, and write the
canonical per-continent elevation cont_elev_<slug>_rf1.npy with a _meta sidecar and an integrity
sidecar.  args: SLUG ERODED_NPY

v6 = v5 + R-B1-10 pit fill (derivations/14_pit_fill.md) + integrity stamp (R-S4-2,
derivations/13_render_sigfpe.md) + a _meta string that names its build and says which land mask
each quoted mean uses.  v5's meta said "v1" and quoted the lake-INCLUDED mean while the acceptance
stats quoted the lake-EXCLUDED one, which is how LP came to be 769 m and 806 m at the same time.
"""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from l3_pit_fill import fill_subsea_pits
from l3_integrity import save_checked

SL, F = sys.argv[1], sys.argv[2]; D = "intermediates/rf1"; B = f"{D}/b1"
h = np.load(F); z = np.load(f"{D}/{SL}_rf1_masks.npz")
LAND = z["land"]; RIFT = z["rift"]; LAKES = z["lakes"]; H, W = h.shape
reg = json.load(open("intermediates/registration_all.json"))[SL]
latspan = abs(reg["lat_deg"][1] - reg["lat_deg"][0])
lat = (reg["lat_deg"][1] - (np.arange(H) / H) * latspan).astype(np.float32)[:, None]
CEILV = 8424.0 if SL not in ("maris", "sironia", "kal_torith") else 2950.0
if SL == "arisca_ulthwain": CEILV = 4640.0
CEIL = (np.where(np.repeat(lat, W, 1) > 55, 2950.0, CEILV) if SL == "lp"
        else np.full((H, W), CEILV)).astype(np.float32)
over = int((h > CEIL).sum())
h = np.minimum(h, CEIL).astype(np.float32)   # the ceiling binds everywhere, incl. droplet sediment
del CEIL
h, pit = fill_subsea_pits(h, LAND, RIFT, LAKES)   # R-B1-10, before the sea is zeroed
h[~LAND] = 0.0                                    # sea carries no elevation; bathymetry is Phase C

ln = LAND & ~LAKES
mean_nolake = float(h[ln].mean()); mean_lake = float(h[LAND].mean())
meta = (f"L3/B1 v6 native elevation {SL} {H}x{W}: base l3_continent_rf1.py (plains/crests/"
        f"lone-by-size/apron/cliffs/dissection/pass saddles 0.35/Riftlands+Sil, polar taper R-B1-7c, "
        f"authored hills R-B1-9, p2-p98 dissection stretch) -> l3_fluvial_rf1.py stream-power K=200 x8 "
        f"per-cell regime (70/25/5 A_crit 400/120/40 km2, D 0.18/0.18/0.09) + droplet texture 1.5/px "
        f"brush 3 -> ceiling clamp {over} cells -> R-B1-10 pit fill ({pit['subzero_cells']} sub-zero "
        f"cells: {pit['estuary_cells']} estuary->0, {pit['closed_cells']} closed->ring min, "
        f"{pit['riftfed_cells']} rift-fed kept); land mean {mean_nolake:.0f} m EXCLUDING lakes / "
        f"{mean_lake:.0f} m including them, max {h.max():.0f} m")
save_checked(f"{D}/cont_elev_{SL}_rf1.npy", h, note=meta)
json.dump({"_meta": meta, "build": "v6", "clamped_cells": over, "pit_fill": pit,
           "land_mean_m_excl_lakes": round(mean_nolake, 1),
           "land_mean_m_incl_lakes": round(mean_lake, 1)},
          open(f"{D}/cont_elev_{SL}_rf1_meta.json", "w"), indent=1)
print(meta)
