"""C1 seam survey, pass 2: the pass-1 numbers were inflated by a mask-definition mismatch.

The continent sheets carry lakes as LAND (B1 lessons #4); the world sheet paints interior water the
same blue as ocean, so the colour test reads it as sea. LP's "17.6% disagreement" was largely one
big red interior blob - its central lakes - not a coastline disagreement at all.

This pass takes the sheet mask as land & ~lakes and splits the remaining disagreement three ways:

  fringe    within FRINGE_KM of open ocean - coastline wiggle and registration slop
  interior  enclosed by agreement - inland seas, and lake-definition residue
  detached  in a union component holding no agreement at all - offshore island fields the two
            drawings place differently

Only the fringe is a seam question. usage: python3 scripts/c1_seam_survey2.py [SLUG ...]
"""
import sys, os, json, numpy as np, cv2
from scipy import ndimage as ndi
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
D = "intermediates/rf1"; OUT = f"{D}/c1"; RED = 8; FRINGE_KM = 200.0
WLAND = np.load(f"{OUT}/_world_land_red{RED}.npy"); Hh, Ww = WLAND.shape
KMPX = 360.0 / Ww * 111.32
FR = max(1, int(round(FRINGE_KM / KMPX)))
wmap = WLAND.copy(); wmap[int(112/120*Hh):, :] = False
lbw, _ = ndi.label(wmap)
reg = json.load(open("intermediates/registration_all.json"))
comp = json.load(open("intermediates/registration_components.json"))
fits = json.load(open("intermediates/rotate_fits.json"))
prep = lambda m: (lambda ys, xs: m[ys.min():ys.max()+1, xs.min():xs.max()+1])(*np.where(m))

def place(slug, drop_lakes=True):
    f = fits[slug]
    wm = np.isin(lbw, comp[slug]["world_components"])
    z = np.load(f"{D}/{slug}_rf1_masks.npz")
    m = z["land"] & (~z["lakes"] if drop_lakes else True)
    m = cv2.resize(m.astype(np.uint8), (m.shape[1]//8, m.shape[0]//8), interpolation=cv2.INTER_NEAREST).astype(bool)
    if f["reflect"]: m = m[:, ::-1]
    lc = prep(ndi.rotate(m.astype(np.uint8), f["rot"], order=0, reshape=True) > 0)
    s = np.sqrt(wm.sum() / max(1, lc.sum()))
    lcs = cv2.resize(lc.astype(np.uint8), (max(1, int(round(lc.shape[1]*s))), max(1, int(round(lc.shape[0]*s)))),
                     interpolation=cv2.INTER_NEAREST).astype(bool)
    ys, xs = np.where(wm)
    wc = np.array(ndi.center_of_mass(prep(wm))); lcent = np.array(ndi.center_of_mass(lcs))
    oy = int(round(wc[0]-lcent[0])) + ys.min(); ox = int(round(wc[1]-lcent[1])) + xs.min()
    can = np.zeros((Hh, Ww), bool)
    y0, x0 = max(0, oy), max(0, ox); y1, x1 = min(Hh, oy+lcs.shape[0]), min(Ww, ox+lcs.shape[1])
    can[y0:y1, x0:x1] = lcs[y0-oy:y1-oy, x0-ox:x1-ox]
    return can, wm

def survey(slug):
    can, wm = place(slug)
    both = can & wm; dis = can ^ wm; union = can | wm
    iou = both.sum() / max(1, union.sum())
    lbu, nu = ndi.label(union, np.ones((3, 3)))
    has = np.zeros(nu+1, bool); np.logical_or.at(has, lbu[both], True)
    detached = dis & ~has[lbu]
    rest = dis & has[lbu]
    lbb, nb = ndi.label(~union, np.ones((3, 3)))
    if nb:
        sz = np.bincount(lbb.ravel()); sz[0] = 0
        open_ocean = lbb == int(np.argmax(sz))
        near = ndi.binary_dilation(open_ocean, np.ones((3, 3)), iterations=FR)
    else:
        near = np.zeros_like(union)
    fringe = rest & near; interior = rest & ~near
    rec = {"slug": slug, "iou_nolakes": round(float(iou), 3),
           "sheet_cells": int(can.sum()), "world_cells": int(wm.sum()),
           "disagree_pct": round(100*dis.sum()/max(1, union.sum()), 1),
           "fringe_cells": int(fringe.sum()), "fringe_pct": round(100*fringe.sum()/max(1, union.sum()), 1),
           "interior_cells": int(interior.sum()), "interior_pct": round(100*interior.sum()/max(1, union.sum()), 1),
           "detached_cells": int(detached.sum()), "detached_pct": round(100*detached.sum()/max(1, union.sum()), 1),
           "fringe_km_per_px": round(KMPX, 1), "fringe_band_px": FR}
    if fringe.any():
        d = ndi.distance_transform_edt(~both)[fringe]
        rec["fringe_reach_p50_km"] = round(float(np.median(d))*KMPX, 0)
        rec["fringe_reach_p95_km"] = round(float(np.percentile(d, 95))*KMPX, 0)
    ys, xs = np.where(union); pad = 20
    sl = (slice(max(0, ys.min()-pad), min(Hh, ys.max()+pad)), slice(max(0, xs.min()-pad), min(Ww, xs.max()+pad)))
    img = np.full(both[sl].shape + (3,), (20, 26, 38), np.uint8)
    img[both[sl]] = (120, 125, 130)
    img[fringe[sl]] = (235, 170, 40)      # amber: the actual seam question
    img[interior[sl]] = (215, 70, 55)     # red: inland water definition
    img[detached[sl]] = (80, 200, 235)    # cyan: island fields placed differently
    Image.fromarray(img).save(f"{OUT}/_C1_seam2_{slug}.png")
    json.dump(rec, open(f"{OUT}/_C1_seam2_{slug}.json", "w"), indent=1)
    print(json.dumps(rec)); return rec

if __name__ == "__main__":
    for s in (sys.argv[1:] or list(reg)):
        if os.path.exists(f"{OUT}/_C1_seam2_{s}.json"): print(f"{s}: cached"); continue
        survey(s)
