"""AU-F1 investigation part 2: per-component diagnostics (size vs bbox_diag, likely_blob, branch counts) to
distinguish blob-induced skeleton noise from genuine dropped geometry, and a visual crop of the panel for a
read-by-eye check."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
sys.path.insert(0, str(RET / "code"))
import extract_strokes as ES

RETURNS = RET / "returns_v1"
reg = json.loads((RETURNS / "REGISTRY.json").read_text(encoding="utf-8"))
entry = next(e for e in reg if e["id"] == "AU-F1")
nb = entry["native_bbox"]; up = entry["upsample"]
panel_bbox = dict(x0=170, y0=480, w=int(round(nb["w"] * up)), h=int(round(nb["h"] * up)))

res = ES.extract_strokes(
    painted_plate_path=str(RETURNS / "PLATE_FJ_AU-F1-marked.png"),
    pristine_plate_path=str(RETURNS / "PLATE_FJ_AU-F1.png"),
    panel_bbox=panel_bbox,
    expected_pristine_sha256=entry["sha256"],
)

for colour in ("red", "orange"):
    print(f"--- {colour} ---")
    for c in res[colour]["components"]:
        ratio = c["size_px"] / max(c["bbox_diag_px"], 1.0)
        print(f"  comp {c['component_id']}: size_px={c['size_px']} bbox_diag={c['bbox_diag_px']} "
              f"ratio={ratio:.2f} likely_blob={c['likely_blob']} n_branches={len(c['branches'])}")

# Visual crop: upscale the panel 4x (nearest) for a clearer look, save full panel + a couple of zoom crops at the
# biggest components.
painted = Image.open(RETURNS / "PLATE_FJ_AU-F1-marked.png").convert("RGB")
x0, y0, w, h = panel_bbox["x0"], panel_bbox["y0"], panel_bbox["w"], panel_bbox["h"]
panel_crop = painted.crop((x0, y0, x0 + w, y0 + h))
panel_crop.resize((w * 3, h * 3), Image.NEAREST).save(str(RET / "code" / "AU-F1_panel_3x.png"))
print("saved AU-F1_panel_3x.png", panel_crop.size)
