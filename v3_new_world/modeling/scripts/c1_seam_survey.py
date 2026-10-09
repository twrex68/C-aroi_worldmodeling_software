"""Phase C1 pre-flight: measure where each continent's registered outline disagrees with the world
sheet's coastline, so the seam treatment can be put to the author as a translation choice with the
measurement behind it (master prompt 2). Measures only - places nothing, writes no elevation.

Reproduces a3_registration_check.py's placement exactly (reflect -> rotate -> area-match scale ->
centroid onto the world component union), then splits the disagreement:

  overhang  continent says LAND, world sheet says sea   (the detailed sheet sticks out)
  shortfall continent says sea,  world sheet says LAND   (the world sheet sticks out)

usage: python3 scripts/c1_seam_survey.py [SLUG ...]      (default: all ten, resumable)
"""
import sys, os, json, numpy as np, cv2
from scipy import ndimage as ndi
from PIL import Image
Image.MAX_IMAGE_PIXELS = None

D = "intermediates/rf1"; OUT = f"{D}/c1"; RED = 8
os.makedirs(OUT, exist_ok=True)
WCACHE = f"{OUT}/_world_land_red{RED}.npy"

def world_land():
    if os.path.exists(WCACHE): return np.load(WCACHE)
    w = np.asarray(Image.open("../../Review/Cëaroi New World Map flat no grid.png").convert("RGB").reduce(RED))
    m = ~((w[:, :, 2].astype(np.int16) - w[:, :, 0]) > 15)
    m = ndi.binary_opening(m, np.ones((2, 2)))
    np.save(WCACHE, m); return m

def prep(m):
    ys, xs = np.where(m); return m[ys.min():ys.max()+1, xs.min():xs.max()+1]

WLAND = world_land(); Hh, Ww = WLAND.shape
POLAR = int(112/120 * Hh)
wmap = WLAND.copy(); wmap[POLAR:, :] = False
lbw, _ = ndi.label(wmap)
reg = json.load(open("intermediates/registration_all.json"))
comp = json.load(open("intermediates/registration_components.json"))
fits = json.load(open("intermediates/rotate_fits.json"))

def survey(slug):
    r = reg[slug]; f = fits[slug]
    # world target: the saved component union (Sironia = A+D+B, author ruling)
    ids = comp[slug]["world_components"]
    wm = np.isin(lbw, ids)
    if not wm.any():                       # fall back to max-overlap inside the saved bbox
        c0, c1 = r["cols"]; r0, r1 = r["rows"]
        x0, x1 = int(c0/256*Ww), int(np.ceil(c1/256*Ww)); y0, y1 = int(r0/120*Hh), int(np.ceil(r1/120*Hh))
        sub = lbw[max(0,y0):min(Hh,y1+1), max(0,x0):min(Ww,x1+1)]
        v, cnt = np.unique(sub[sub > 0], return_counts=True)
        wm = (lbw == int(v[np.argmax(cnt)]))
    wmc = prep(wm)
    m = np.load(f"{D}/{slug}_rf1_masks.npz")["land"]
    m = cv2.resize(m.astype(np.uint8), (m.shape[1]//8, m.shape[0]//8), interpolation=cv2.INTER_NEAREST).astype(bool)
    if f["reflect"]: m = m[:, ::-1]
    lc = prep(ndi.rotate(m.astype(np.uint8), f["rot"], order=0, reshape=True) > 0)
    s = np.sqrt(wm.sum() / max(1, lc.sum()))
    lcs = cv2.resize(lc.astype(np.uint8), (max(1, int(round(lc.shape[1]*s))), max(1, int(round(lc.shape[0]*s)))),
                     interpolation=cv2.INTER_NEAREST).astype(bool)
    ys, xs = np.where(wm); wy0, wx0 = ys.min(), xs.min()
    wc = np.array(ndi.center_of_mass(wmc)); lcent = np.array(ndi.center_of_mass(lcs))
    oy = int(round(wc[0]-lcent[0])) + wy0; ox = int(round(wc[1]-lcent[1])) + wx0
    can = np.zeros((Hh, Ww), bool)
    y0, x0 = max(0, oy), max(0, ox); y1, x1 = min(Hh, oy+lcs.shape[0]), min(Ww, ox+lcs.shape[1])
    can[y0:y1, x0:x1] = lcs[y0-oy:y1-oy, x0-ox:x1-ox]

    both = can & wm; over = can & ~wm; short = wm & ~can
    iou = both.sum() / max(1, (can | wm).sum())
    # how far does the disagreement reach? distance of each disagreeing cell from the agreed area
    dist_over = ndi.distance_transform_edt(~both)[over] if over.any() else np.array([0.])
    dist_short = ndi.distance_transform_edt(~both)[short] if short.any() else np.array([0.])
    kmpx = 360.0 / Ww * 111.32                     # equatorial km per reduced-world pixel
    rec = {"slug": slug, "iou": round(float(iou), 3), "rot": f["rot"], "reflect": f["reflect"],
           "scale": round(float(s), 4),
           "world_cells": int(wm.sum()), "sheet_cells": int(can.sum()),
           "agree": int(both.sum()),
           "overhang_cells": int(over.sum()), "overhang_pct_of_sheet": round(100*over.sum()/max(1,can.sum()), 1),
           "shortfall_cells": int(short.sum()), "shortfall_pct_of_world": round(100*short.sum()/max(1,wm.sum()), 1),
           "overhang_reach_p50_km": round(float(np.median(dist_over))*kmpx, 0),
           "overhang_reach_p95_km": round(float(np.percentile(dist_over, 95))*kmpx, 0),
           "shortfall_reach_p50_km": round(float(np.median(dist_short))*kmpx, 0),
           "shortfall_reach_p95_km": round(float(np.percentile(dist_short, 95))*kmpx, 0),
           "km_per_reduced_px_equator": round(kmpx, 1)}
    # overlay: agreed grey, overhang red, shortfall blue, cropped to the union bbox
    u = can | wm; ys, xs = np.where(u)
    pad = 20
    sl = (slice(max(0, ys.min()-pad), min(Hh, ys.max()+pad)), slice(max(0, xs.min()-pad), min(Ww, xs.max()+pad)))
    img = np.zeros(both[sl].shape + (3,), np.uint8); img[:] = (20, 26, 38)
    img[both[sl]] = (120, 125, 130); img[over[sl]] = (215, 70, 55); img[short[sl]] = (60, 120, 210)
    Image.fromarray(img).save(f"{OUT}/_C1_seam_{slug}.png")
    json.dump(rec, open(f"{OUT}/_C1_seam_{slug}.json", "w"), indent=1)
    print(json.dumps(rec))
    return rec

if __name__ == "__main__":
    slugs = sys.argv[1:] or list(reg)
    for s in slugs:
        if os.path.exists(f"{OUT}/_C1_seam_{s}.json"):
            print(f"{s}: cached"); continue
        survey(s)
