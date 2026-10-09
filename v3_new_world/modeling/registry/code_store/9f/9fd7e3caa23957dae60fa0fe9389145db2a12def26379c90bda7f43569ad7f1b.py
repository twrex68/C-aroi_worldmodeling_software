"""
fit_refine_v11.py — stage 1b of the v11 rebuild: constrained refits for the three sheets
where a free IoU fit against the Koppen anchor is not the right objective.

Why each needs special handling:

  lishan_palantine -- the art's northern fjord network is a DELIBERATE canon revision and
      reaches ~+59N, while the anchor (an earlier stitch) stops at +47.6N. A free fit tries
      to reconcile a revised shape against a stale one and compensates by shrinking the
      sheet 15%. Fixed by fitting only on the canonically-unchanged south (lat <= +5N, the
      registration curve session 2 established) and holding the scale at the sheet's own
      measured grid pitch.

  kal_ushar -- the author has ruled the zoom is at an odd scale and must be enlarged 1.315x
      so its size matches Altruëasia in the combined sheet. Its shape therefore deliberately
      differs from the anchor (~15% narrower E-W), so IoU is the wrong objective. Position is
      fixed by matching the warped continent's centroid to the anchor's Kal Ushar centroid.

  back_side -- the sheet is exactly 120 x 60 drawn squares, which canon pins to
      205.714 x 102.857 deg. Scale is therefore known exactly and is locked; only position
      is fitted.
"""
import json, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, "/tmp/claude-0/-home-claude/cf538d4c-b292-51e8-abc5-489e3d3bc618/scratchpad")
from helpers_v11 import *

ART = "/mnt/user-data/uploads/Cëaroi/Claude output/_review_downsampled_3072/"
anchor = anchor_to_model(anchor_land_mask(ART + "koppen_land.npy"))
LAT, LON = latlon_grids()
reg = json.load(open("v11_registration.json"))

def region_cells(la0, la1, lo0, lo1, step=3):
    lo, hi = lo0 % 360.0, lo1 % 360.0
    inlon = (LON >= lo) & (LON <= hi) if lo <= hi else (LON >= lo) | (LON <= hi)
    r = (LAT >= la0) & (LAT <= la1) & inlon
    s = np.zeros_like(r); s[::step, ::step] = True
    return r & s

# ---------------------------------------------------------- 1. Lishan / Palantine
art = art_land_mask(ART + "Lishan and Palantine expanded - multiple lakes no grid.jpg")
dpp0 = DEG_PER_SQUARE / 45.22
r = region_cells(-22, 5, 354, 96)          # canonically-unchanged south only
lat1, lon1, anc1 = LAT[r], LON[r], anchor[r]
ones = np.ones(lat1.shape, bool)
best = fit_rect_sheet(art, anc1, lat1, lon1, ones,
                      np.linspace(45, 75, 13), np.linspace(-12, 12, 13),
                      np.linspace(dpp0 * 0.97, dpp0 * 1.03, 5), refine=4)
iou, lt, ll, dp = best
print("lishan_palantine  south-only IoU %.4f  lat_top %+.2f  lon_left %.2f  dpp %.6f (%.2f px/sq)"
      % (iou, lt, ll % 360, dp, DEG_PER_SQUARE / dp))
v, ins = rect_sample(art, LAT, LON, lt, ll, dp)
lp = v & ins
print("   -> warped L/P frame: land %d cells, lat %.1f..%.1f"
      % (lp.sum(), lat_of_row(np.where(lp.any(1))[0].max()), lat_of_row(np.where(lp.any(1))[0].min())))
reg["lishan_palantine"].update(iou=round(float(iou), 4), lat_top=round(float(lt), 4),
                               lon_left=round(float(ll) % 360, 4), deg_per_px=float(dp),
                               px_per_square=round(DEG_PER_SQUARE / float(dp), 3),
                               fit_note="south-only (lat<=+5N); scale held at measured pitch")

# ---------------------------------------------------------- 2. Kal Ushar (centroid match)
art = art_land_mask(ART + "Kal Ushar lake and mountain change no grid.jpg")
dp = DEG_PER_SQUARE / (72.5 / 1.315)
lab, n = ndimage.label(anchor, np.ones((3, 3)))
# anchor's Kal Ushar: the component whose centroid sits near +28.8N / 131.5E
tgt = None
for b in range(1, n + 1):
    rs, cs = np.where(lab == b)
    if len(rs) < 20000: continue
    la, lo = lat_of_row(rs.mean()), lon_of_col(cs.mean())
    if 10 < la < 45 and 110 < lo < 150:
        tgt = (la, lo, len(rs)); break
print("kal_ushar anchor centroid: %.2fN %.2fE (%d cells)" % tgt)
ys, xs = np.where(art)
art_cy, art_cx = ys.mean(), xs.mean()
lt = tgt[0] + art_cy * dp
ll = (tgt[1] - art_cx * dp) % 360.0
v, ins = rect_sample(art, LAT, LON, lt, ll, dp)
ku = v & ins
rs, cs = np.where(ku)
print("kal_ushar  lat_top %+.2f lon_left %.2f dpp %.6f -> %d cells, lat %.1f..%.1f lon %.1f..%.1f"
      % (lt, ll, dp, ku.sum(), lat_of_row(rs.max()), lat_of_row(rs.min()),
         lon_of_col(cs.min()), lon_of_col(cs.max())))
reg["kal_ushar"].update(lat_top=round(float(lt), 4), lon_left=round(float(ll), 4),
                        deg_per_px=float(dp), px_per_square=round(DEG_PER_SQUARE / dp, 3),
                        fit_note="centroid-matched to anchor; scale locked at 1.315x zoom per author ruling")

# ---------------------------------------------------------- 3. back side (scale locked)
art = art_land_mask(ART + "Cëaroi back side texture and passes no grid.jpg")
h, w = art.shape
dp = 205.714285 / w                        # 120 squares x 1.714286 deg, canon-exact
print("back_side locked dpp %.6f -> frame %.2f x %.2f deg (rows %.2f)" % (dp, h * dp, w * dp, h * dp))
r = region_cells(-52, 52, 160, 330)
lat1, lon1, anc1 = LAT[r], LON[r], anchor[r]
ones = np.ones(lat1.shape, bool)
best = fit_rect_sheet(art, anc1, lat1, lon1, ones,
                      np.linspace(40, 60, 11), np.linspace(146, 170, 13),
                      np.array([dp]), refine=4)
iou, lt, ll, _ = best
print("back_side  IoU %.4f  lat_top %+.2f  lon_left %.2f" % (iou, lt, ll % 360))
reg["back_side"].update(iou=round(float(iou), 4), lat_top=round(float(lt), 4),
                        lon_left=round(float(ll) % 360, 4), deg_per_px=float(dp),
                        px_per_square=round(DEG_PER_SQUARE / dp, 3),
                        fit_note="scale locked: 120x60 drawn squares = 205.714 x 102.857 deg (canon)")

json.dump(reg, open("v11_registration.json", "w"), indent=2)
print("\nupdated v11_registration.json")
