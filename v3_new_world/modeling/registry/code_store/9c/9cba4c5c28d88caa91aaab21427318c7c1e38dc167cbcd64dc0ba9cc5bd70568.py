"""Ten-sheet B1 look-test montage, and v5-vs-v6 before/after panels for the pit fill.

Deliberately PIL-only: OpenCV's import is what exposes a process to the machine SIGFPE
(derivations/13_render_sigfpe.md), and a review render should not be part of that lottery.

  python3 scripts/l3_b1_montage.py all   [TAG]          -> b1/_B1_RELIEF_ALL_<TAG>.jpg
  python3 scripts/l3_b1_montage.py ba SLUG X Y [SIZE]   -> b1/_B1_BA_<slug>_<x>_<y>.jpg
"""
import sys, os, numpy as np
from PIL import Image, ImageDraw

D = "intermediates/rf1"; B = f"{D}/b1"; P = f"{B}/_pre-rerun"
SHEETS = ["lp", "alturasia", "kethara", "karas_guran", "ela_tarem",
          "arisca_ulthwain", "kal_ushar", "kal_torith", "maris", "sironia"]

def montage(tag="v6", cols=5, cell=(600, 600), pad=8):
    W, Hc = cell
    sheet = Image.new("RGB", (cols * (W + pad) + pad, 2 * (Hc + pad + 18) + pad), (16, 16, 18))
    dr = ImageDraw.Draw(sheet)
    for i, sl in enumerate(SHEETS):
        f = f"{B}/_B1_relief_{sl}.jpg"
        if not os.path.exists(f): continue
        im = Image.open(f); im.thumbnail((W, Hc), Image.LANCZOS)
        cx = pad + (i % cols) * (W + pad); cy = pad + (i // cols) * (Hc + pad + 18)
        dr.text((cx + 2, cy), f"{sl}", fill=(215, 215, 220))
        sheet.paste(im, (cx + (W - im.width) // 2, cy + 18 + (Hc - im.height) // 2))
    out = f"{B}/_B1_RELIEF_ALL_{tag}.jpg"
    sheet.save(out, quality=90); print("wrote", out, sheet.size)
    return out

def shade(h, kmpx, ve=2.6):
    """same hillshade the B1 renderer uses, on a small window, in float64 to stay boring"""
    gy, gx = np.gradient(h.astype(np.float64), kmpx * 1000.0)
    s = np.arctan(np.hypot(gx, gy) * ve); a = np.arctan2(-gx, gy)
    v = np.clip(np.sin(np.radians(42)) * np.cos(s) +
                np.cos(np.radians(42)) * np.sin(s) * np.cos(np.radians(315) - a), 0, 1)
    return 0.25 + 0.95 * v

def ramp(h, v):
    lv = np.array([-3700, -300, 0, 300, 900, 1800, 3000, 4400, 6000, 8424], np.float64)
    st = np.array([[70,45,40],[150,120,85],[120,150,95],[95,140,80],[135,160,85],[170,165,100],
                   [165,135,95],[155,140,130],[225,225,228],[252,252,255]], np.float64)
    col = np.zeros(h.shape + (3,))
    for i in range(len(lv) - 1):
        m = (h >= lv[i]) & (h < lv[i + 1])
        if m.any():
            t = ((h[m] - lv[i]) / (lv[i + 1] - lv[i]))[..., None]
            col[m] = st[i] * (1 - t) + st[i + 1] * t
    col[h >= lv[-1]] = st[-1]
    return np.clip(col * v[..., None], 0, 255).astype(np.uint8)

def before_after(sl, x, y, S=900):
    a = np.load(f"{P}/cont_elev_{sl}_rf1_v5-prepitfill.npy", mmap_mode="r")
    b = np.load(f"{D}/cont_elev_{sl}_rf1.npy", mmap_mode="r")
    H, W = b.shape
    y0 = int(np.clip(y - S // 2, 0, H - S)); x0 = int(np.clip(x - S // 2, 0, W - S))
    imgs = []
    for arr, lab in ((a, "v5  (before)"), (b, "v6  (after)")):
        w = np.array(arr[y0:y0 + S, x0:x0 + S], dtype=np.float32)
        im = Image.fromarray(ramp(w.astype(np.float64), shade(w, 0.27)))
        ImageDraw.Draw(im).text((8, 8), lab, fill=(255, 60, 60))
        imgs.append(im)
    out_im = Image.new("RGB", (2 * S + 12, S), (16, 16, 18))
    out_im.paste(imgs[0], (0, 0)); out_im.paste(imgs[1], (S + 12, 0))
    out = f"{B}/_B1_BA_{sl}_{x0}_{y0}.jpg"
    out_im.save(out, quality=92); print("wrote", out)
    return out

if __name__ == "__main__":
    if sys.argv[1] == "all":
        montage(sys.argv[2] if len(sys.argv) > 2 else "v6")
    else:
        sl, x, y = sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
        before_after(sl, x, y, int(sys.argv[5]) if len(sys.argv) > 5 else 900)

def diffmap(sl, ds=4):
    """Where did the pit fill touch, and by how much. v6 - v5, signed, at 1/ds resolution."""
    a = np.load(f"{P}/cont_elev_{sl}_rf1_v5-prepitfill.npy", mmap_mode="r")
    b = np.load(f"{D}/cont_elev_{sl}_rf1.npy", mmap_mode="r")
    z = np.load(f"{D}/{sl}_rf1_masks.npz"); land = z["land"]
    H, W = b.shape; oh, ow = H // ds, W // ds
    lift = np.zeros((oh, ow), np.float32); touched = np.zeros((oh, ow), np.float32)
    for r in range(0, oh * ds, 512 * ds):
        rr = slice(r, min(r + 512 * ds, oh * ds))
        d = np.array(b[rr], np.float32) - np.array(a[rr], np.float32)
        t = (np.abs(d) > 0.01) & land[rr]
        nb = d.shape[0] // ds
        lift[r // ds:r // ds + nb] = d[:nb*ds, :ow*ds].reshape(nb, ds, ow, ds).max(axis=(1, 3))
        touched[r // ds:r // ds + nb] = t[:nb*ds, :ow*ds].reshape(nb, ds, ow, ds).mean(axis=(1, 3))
    img = np.zeros((oh, ow, 3), np.uint8)
    ls = land[:oh*ds:ds, :ow*ds:ds]
    img[ls] = (55, 70, 45); img[~ls] = (28, 40, 58)
    m = touched > 0
    if m.any():
        v = np.clip(np.log10(np.clip(lift[m], 1, None)) / 4.0, 0, 1)      # 1 m -> 10 km
        img[m] = np.stack([(60 + 195 * v), (200 - 170 * v), (90 - 70 * v)], -1).astype(np.uint8)
    im = Image.fromarray(img)
    dr = ImageDraw.Draw(im)
    dr.text((6, 6), f"{sl}: cells raised by the R-B1-10 pit fill  (green 1 m -> red 10 km)",
            fill=(235, 235, 240))
    out = f"{B}/_B1_PITDIFF_{sl}.jpg"
    im.save(out, quality=90); print("wrote", out, im.size, "touched cells frac %.4f" % float((touched > 0).mean()))
    return out
