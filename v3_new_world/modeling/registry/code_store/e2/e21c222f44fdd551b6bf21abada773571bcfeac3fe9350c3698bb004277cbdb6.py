"""
fit_sheets_v11.py — register every rectilinear reference sheet against the Koppen anchor.

Stage 1 of the v11 rebuild. Produces modeling/derivations/v11_registration.json, consumed
by build_v11.py. Reports IoU per sheet so a bad registration is visible before any mask is
written.

Method: one uniform procedure for every sheet -- coarse-to-fine search over
(lat_top, lon_left, deg_per_px) maximising Jaccard overlap against
CEAROI_L7_koppen_v2_web.png (the only absolutely-referenced source), restricted to the
continent's own region. Initial deg_per_px comes from each sheet's measured grid pitch at
the canon 1.714286 deg/square; it is then allowed to vary +/-8% except where the author
has ruled the scale (Kal Ushar).
"""
import json, sys
import numpy as np
sys.path.insert(0, "/tmp/claude-0/-home-claude/cf538d4c-b292-51e8-abc5-489e3d3bc618/scratchpad")
from helpers_v11 import *

ART = "/mnt/user-data/uploads/Cëaroi/Claude output/_review_downsampled_3072/"
ANCHOR = ART + "koppen_land.npy"

anchor = anchor_to_model(anchor_land_mask(ANCHOR))
LAT, LON = latlon_grids()
print("anchor on model grid: land fraction %.4f" % anchor.mean())

DPS = DEG_PER_SQUARE

def dpp_from_pitch(px_per_square):
    return DPS / px_per_square

# sheet, file, measured px/square, region (lat_lo, lat_hi, lon_lo, lon_hi), scale locked?
SHEETS = [
    ("lishan_palantine", "Lishan and Palantine expanded - multiple lakes no grid.jpg",
     45.22, (-22, 70, 354, 96), False),
    ("ulthwain_arisca", "Southern front continents with island chain - texture and passes no grid.jpg",
     46.79, (-58, -4, 358, 92), False),
    ("alturasia", "Altruëasia texture lakes and passes no grid .jpg",
     92.0, (-48, 18, 93, 162), False),
    ("kal_ushar", "Kal Ushar lake and mountain change no grid.jpg",
     72.5 / 1.315, (6, 52, 100, 160), True),      # author ruling: zoom enlarged 1.315x
    ("ela_tarem", "Ela Tarëm 2.jpg",
     77.0, (-40, 28, 316, 366), False),
    ("back_side", "Cëaroi back side texture and passes no grid.jpg",
     25.60, (-52, 52, 160, 330), False),
]

def region_cells(lat_lo, lat_hi, lon_lo, lon_hi, step=3):
    lo, hi = lon_lo % 360.0, lon_hi % 360.0
    inlon = (LON >= lo) & (LON <= hi) if lo <= hi else (LON >= lo) | (LON <= hi)
    reg = (LAT >= lat_lo) & (LAT <= lat_hi) & inlon
    sub = np.zeros_like(reg); sub[::step, ::step] = True
    return reg & sub

out = {}
for name, fn, pitch, (la0, la1, lo0, lo1), locked in SHEETS:
    art = art_land_mask(ART + fn)
    h, w = art.shape
    dpp0 = dpp_from_pitch(pitch)
    reg = region_cells(la0, la1, lo0, lo1)
    lat1, lon1, anc1 = LAT[reg], LON[reg], anchor[reg]
    ones = np.ones(lat1.shape, bool)

    # sheet spans, at the initial scale
    span_lat, span_lon = h * dpp0, w * dpp0
    lt_lo, lt_hi = la1 - 0.35 * span_lat, la1 + 0.35 * span_lat
    ll_lo, ll_hi = lo0 - 0.35 * span_lon, lo0 + 0.35 * span_lon
    dpr = np.array([dpp0]) if locked else np.linspace(dpp0 * 0.92, dpp0 * 1.08, 5)

    best = fit_rect_sheet(art, anc1, lat1, lon1, ones,
                          np.linspace(lt_lo, lt_hi, 9), np.linspace(ll_lo, ll_hi, 9),
                          dpr, refine=4)
    iou, lt, ll, dp = best
    out[name] = dict(file=fn, iou=round(float(iou), 4), lat_top=round(float(lt), 4),
                     lon_left=round(float(ll) % 360.0, 4), deg_per_px=float(dp),
                     px_per_square=round(DPS / float(dp), 3), shape=[int(h), int(w)],
                     region=[la0, la1, lo0, lo1], scale_locked=bool(locked))
    print("%-18s IoU %.4f  lat_top %+7.2f  lon_left %7.2f  dpp %.6f  (%.2f px/sq)  frame %.1f x %.1f deg"
          % (name, iou, lt, ll % 360.0, dp, DPS / dp, h * dp, w * dp))

out["_polar_north"] = dict(NORTH_POLE, file="Cëaroi north pole geo No Grid.jpg",
                           note="fitted 92.5% hit vs anchor; k from canon belt +/-51.43")
out["_polar_south"] = dict(SOUTH_POLE, file="Cëaroi South Pole - Polnaria no grid.jpg",
                           note="coastline-fitted RMS 0.95 deg; k from canon belt +/-51.43")
out["_constants"] = dict(deg_per_square=DPS, mi_per_square=MI_PER_SQUARE,
                         mi_per_deg=MI_PER_DEG, belt_lat=BELT_LAT)

with open("v11_registration.json", "w") as f:
    json.dump(out, f, indent=2)
print("\nwrote v11_registration.json")
