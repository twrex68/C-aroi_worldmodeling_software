"""S13 W2 -- the rasterized npz per layout (plan r2 Sec4.3: 'the rasterized npz per layout (reuse builder_P1's
rasterizer pattern; valley_weight etc.)'), complementing the editable control_<L>_full.json. One combined
valley_weight (max over every trunk+tributary corridor), divide_weight, and a quiet_area/focal_form boolean mask,
all window-local (same frame as every plate), float32/bool.
"""
import json

import numpy as np

import ws_common as C
import raster_lib as RL


def build_npz(design, ctx):
    geom = ctx["geom"]
    H, W = ctx["land_district"].shape
    valley_weight = np.zeros((H, W), np.float32)
    divide_weight = np.zeros((H, W), np.float32)
    quiet_mask = np.zeros((H, W), bool)
    focal_mask = np.zeros((H, W), bool)
    for feat in design["features"]:
        pts_local = [(p["y"], p["x"]) for p in feat.get("centreline_local", [])] if "centreline_local" in feat else None
        if feat["kind"] in ("trunk_valley", "tributary_valley"):
            w = RL.rasterize_feature_weight(pts_local, feat["stations"], geom, (H, W))
            valley_weight = np.maximum(valley_weight, w)
        elif feat["kind"] == "divide_segment":
            stations = [dict(frac=0.0, width_km=feat["crest_width_km"]), dict(frac=1.0, width_km=feat["crest_width_km"])]
            w = RL.rasterize_feature_weight(pts_local, stations, geom, (H, W))
            divide_weight = np.maximum(divide_weight, w)
        elif feat["kind"] == "quiet_area" and feat.get("polygon_local"):
            poly = feat["polygon_local"]
            # fill via matplotlib-free scanline using PIL
            from PIL import Image, ImageDraw
            im = Image.new("L", (W, H), 0)
            ImageDraw.Draw(im).polygon([(p["x"], p["y"]) for p in poly], fill=1)
            quiet_mask |= np.array(im, bool)
        elif feat["kind"] == "focal_form" and feat.get("polygon_local"):
            poly = feat["polygon_local"]
            from PIL import Image, ImageDraw
            im = Image.new("L", (W, H), 0)
            ImageDraw.Draw(im).polygon([(p["x"], p["y"]) for p in poly], fill=1)
            focal_mask |= np.array(im, bool)
    return dict(valley_weight=valley_weight, divide_weight=divide_weight, quiet_mask=quiet_mask,
                focal_mask=focal_mask, window_y0=ctx["win"]["y0"], window_x0=ctx["win"]["x0"],
                window_h=ctx["win"]["h"], window_w=ctx["win"]["w"])


def main():
    ctx = C.load_context()
    for lid in ("L1", "L2", "L3"):
        design = json.loads((C.WS / f"control_{lid}_full.json").read_text(encoding="utf-8"))
        data = build_npz(design, ctx)
        np.savez_compressed(C.WS / f"control_{lid}_rasterized.npz", **data)
        print("wrote", f"control_{lid}_rasterized.npz", "valley_weight>0 px:", int((data["valley_weight"] > 0).sum()))


if __name__ == "__main__":
    main()
