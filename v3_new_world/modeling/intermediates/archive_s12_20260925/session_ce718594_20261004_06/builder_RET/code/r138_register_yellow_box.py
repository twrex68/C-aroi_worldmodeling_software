"""R138: register the author's new yellow falls-box (session image 2.webp) against the LP east confirmation plate
(sha 3a8adb97..., confirmed matching the current on-disk file), invert through the exact panel transform used by
make_confirmation_plate.py's _render()/make_plate() to get native sheet coordinates.
"""
import json
import sys
from pathlib import Path

import numpy as np

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
sys.path.insert(0, str(RET / "code"))


def robust_load(path, attempts=8):
    last_err = None
    for _ in range(attempts):
        try:
            with open(path, "r", encoding="utf-8") as fh:
                return json.loads(fh.read())
        except json.JSONDecodeError as e:
            last_err = e
    raise last_err


control = robust_load(RET / "controls" / "control_LPF-b1_full.json")
win = control["window"]
mid_w = win["w"] // 2
east = dict(y0=win["y0"], x0=win["x0"] + mid_w, h=win["h"], w=win["w"] - mid_w)
print("LP full window:", win, " mid_w:", mid_w, " east sub-window:", east)

LEM_EXTENT_LP = (23, 12, 3306, 8127)  # (ly0, lx0, lh, lw), from make_confirmation_plate.py
ly0, lx0, lh, lw = LEM_EXTENT_LP
cy0, cx0, ch, cw = east["y0"], east["x0"], east["h"], east["w"]
gy0, gx0 = max(cy0, ly0), max(cx0, lx0)
gy1, gx1 = min(cy0 + ch, ly0 + lh), min(cx0 + cw, lx0 + lw)
print("clipped display window (global native coords): y", gy0, gy1, " x", gx0, gx1, " clipped?", (gy0, gx0, gy1, gx1) != (cy0, cx0, cy0 + ch, cx0 + cw))

H_panel = gy1 - gy0
W_panel = gx1 - gx0
print("panel pixel size (== native cell count, 1:1):", H_panel, "x", W_panel)

# canvas layout from _render(): MARGIN_TOP=40, MARGIN_SIDE=20; AFTER panel top-left = (MARGIN_SIDE*2+W_panel, MARGIN_TOP)
MARGIN_TOP, MARGIN_SIDE = 40, 20
after_x0_canvas = MARGIN_SIDE + W_panel + MARGIN_SIDE
after_y0_canvas = MARGIN_TOP
print("AFTER panel top-left in FULL-RES canvas pixels:", after_x0_canvas, after_y0_canvas)

# the detected yellow box in the 2000x1280 preview (author's image)
# comp15: y=372-385, x=1129-1139 (preview pixels)
preview_size = (2000, 1280)
full_size = (8068, 5164)  # confirmed via PIL on the actual on-disk LP_east_confirmation.png
scale = full_size[0] / preview_size[0]
print("preview->full scale factor:", scale, " (check y:", full_size[1] / preview_size[1], ")")

box_preview = dict(y0=372, y1=385, x0=1129, x1=1139)
box_full = {k: v * scale for k, v in box_preview.items()}
print("yellow box in FULL-RES canvas pixels:", box_full)

# convert full-res canvas pixel -> native coords (within the AFTER/east panel)
def canvas_to_native(cx, cy):
    local_x = cx - after_x0_canvas
    local_y = cy - after_y0_canvas
    native_x = local_x + gx0
    native_y = local_y + gy0
    return native_y, native_x

native_tl = canvas_to_native(box_full["x0"], box_full["y0"])
native_br = canvas_to_native(box_full["x1"], box_full["y1"])
print("\nYELLOW BOX native bbox: y", round(native_tl[0], 1), "-", round(native_br[0], 1),
      " x", round(native_tl[1], 1), "-", round(native_br[1], 1))

result = dict(preview_box=box_preview, full_res_box=box_full, east_subwindow=east,
              clipped_display_window=dict(y0=gy0, x0=gx0, y1=gy1, x1=gx1),
              native_bbox=dict(y0=native_tl[0], y1=native_br[0], x0=native_tl[1], x1=native_br[1]))
(RET / "code" / "r138_yellow_box_registration.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
