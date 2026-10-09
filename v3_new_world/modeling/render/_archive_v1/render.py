"""Cëaroi render engine — CLI.
  python render.py --region lp_heart --width 3200 --styles ABC
Outputs <v3>/layers/renders/hires/<region>_<style>_<W>.jpg + .json (meta). Terrain cached per region/width.
"""
import argparse, json, os, time
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import engine as en, styles as st

def font(sz):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        if os.path.exists(p): return ImageFont.truetype(p, sz)
    try:
        import matplotlib; return ImageFont.truetype(os.path.join(matplotlib.get_data_path(), "fonts/ttf/DejaVuSans.ttf"), sz)
    except Exception: return ImageFont.load_default()

def caption(img, title, sub, km):
    h, w = img.shape[:2]; bar = max(44, w // 45)
    pil = Image.fromarray(img); canvas = Image.new("RGB", (w, h + bar), (18, 22, 28)); canvas.paste(pil, (0, 0))
    d = ImageDraw.Draw(canvas); f1 = font(int(bar * 0.42)); f2 = font(int(bar * 0.26))
    d.text((bar * 0.4, h + bar * 0.08), title, fill=(236, 232, 222), font=f1)
    d.text((bar * 0.4, h + bar * 0.60), sub, fill=(170, 170, 170), font=f2)
    for L in (100, 200, 250, 500, 1000, 2000):              # scale bar ~ 1/8 width
        if L / km > w / 10: break
    Lpx = L / km; x1 = w - bar * 0.5; x0 = x1 - Lpx; y = h + bar * 0.62
    d.rectangle([x0, y, x1, y + bar * 0.12], fill=(236, 232, 222))
    d.text((x0, h + bar * 0.1), f"{L:.0f} km  ({L*0.621:.0f} mi)", fill=(236, 232, 222), font=f2)
    return np.asarray(canvas)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--region", default="lp_heart"); ap.add_argument("--width", type=int, default=3200)
    # style C = canonical house style (author choice 2026-09-16)
    ap.add_argument("--styles", default="C"); ap.add_argument("--root", default=None); ap.add_argument("--out", default=None)
    ap.add_argument("--no-cache", action="store_true")
    a = ap.parse_args()
    root = en.find_root(a.root); P = en.paths(root); out = a.out or P["out"]; os.makedirs(out, exist_ok=True)
    T = en.build_terrain(root, a.region, a.width, cache=not a.no_cache)
    b = [float(v) for v in T["bounds"]]
    win = en.Window(*b, a.width, lat_ts=0.0 if a.region == "world" else None)
    for s in a.styles:
        t0 = time.time(); name, fn = st.STYLES[s]
        img = st.to_u8(fn(T, win))
        sub = f"Cëaroi v3 · L3 topography & bathymetry · {a.region} {b[0]:.0f}–{b[1]:.0f}°E {b[2]:.0f}–{b[3]:.0f}°N · {float(T['km']):.2f} km/px · rivers provisional (pre-L8)"
        img = caption(img, f"Style {s} — {name}", sub, float(T["km"]))
        fn_ = os.path.join(out, f"{a.region}_style{s}_{a.width}.jpg")
        Image.fromarray(img).save(fn_, quality=93, subsampling=0)
        json.dump({"_meta": str(T["_meta"]), "style": s, "style_name": name, "file": os.path.basename(fn_),
                   "render_seconds": round(time.time() - t0, 1)}, open(fn_[:-4] + ".json", "w"), indent=1)
        en.log("wrote", fn_, f"{time.time()-t0:.0f}s")

if __name__ == "__main__":
    main()
