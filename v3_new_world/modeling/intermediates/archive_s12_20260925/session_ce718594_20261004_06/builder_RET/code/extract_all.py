"""builder_RET STEP 1 -- extract strokes from all 7 returned plates, invert through the panel transform to native
sheet cells, and run the fixed (component-aware) coverage audit. Writes one JSON per plate to
builder_RET/extractions/<ID>_extracted.json with both panel-local and native-global polylines, plus a coverage
summary table across all 7 plates.

Panel bbox derivation (read-only against make_marking_plates.py, not reused code): the single terrain panel on
every R133 marking plate sits at PANEL_X=MARGIN_LEFT=170, PANEL_Y=MARGIN_TOP=480 (both constants, independent of
caption length which only affects the margin BELOW the panel), panel pixel size = round(native_w*upsample) x
round(native_h*upsample). Verified against every plate's own REGISTRY image_size (canvas_w = panel_w+170+60).
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
sys.path.insert(0, str(RET / "code"))
import extract_strokes as ES
import coverage_v2 as CV

MARGIN_LEFT, MARGIN_TOP = 170, 480
RETURNS = RET / "returns_v1"
OUT = RET / "extractions"
OUT.mkdir(exist_ok=True)

MARKED_FILES = {
    "AU-F1": "PLATE_FJ_AU-F1-marked.png",
    "AU-F2": "PLATE_FJ_AU-F2 marked.png",
    "AU-F3": "PLATE_FJ_AU-F3 marked.png",
    "ET-F1": "PLATE_FJ_ET-F1 marked.png",
    "ET-F2": "PLATE_FJ_ET-F2 Marked.png",
    "KE-F1": "PLATE_FJ_KE-F1 marked.png",
    "KE-F2": "PLATE_FJ_KE-F2 marked.png",
}


def native_from_panel(py, px, nb, upsample):
    """panel-local pixel (y,x) -> native GLOBAL sheet cell (y,x)."""
    return nb["y0"] + py / upsample, nb["x0"] + px / upsample


def poly_to_native(poly, nb, upsample):
    return [[*native_from_panel(p[0], p[1], nb, upsample)] for p in poly]


def process_plate(entry):
    pid = entry["id"]
    nb = entry["native_bbox"]
    up = entry["upsample"]
    panel_w = int(round(nb["w"] * up))
    panel_h = int(round(nb["h"] * up))
    panel_bbox = dict(x0=MARGIN_LEFT, y0=MARGIN_TOP, w=panel_w, h=panel_h)
    painted = RETURNS / MARKED_FILES[pid]
    pristine = RETURNS / entry["file"]

    res = ES.extract_strokes(
        painted_plate_path=str(painted), pristine_plate_path=str(pristine),
        panel_bbox=panel_bbox, expected_pristine_sha256=entry["sha256"],
    )

    mine = np.array(Image.open(pristine).convert("RGB"))
    auth_rgb = np.array(Image.open(painted).convert("RGB"))
    diff = np.any(mine != auth_rgb, axis=2)
    hue, sat, val = ES.rgb_to_hsv_np(auth_rgb.astype(np.float64))
    x0, y0, w, h = panel_bbox["x0"], panel_bbox["y0"], panel_bbox["w"], panel_bbox["h"]

    cov = {}
    for colour, close_iters in (("red", 2), ("orange", 3)):
        ink_full = CV.ink_mask_for_colour(diff, hue, sat, colour)
        ink_p = ink_full[y0:y0 + h, x0:x0 + w]
        cres = CV.component_coverage(ink_p, res[colour]["components"], px_per_cell=up, close_iters=close_iters)
        cov[colour] = dict(share=cres["share"], total_ink=cres["total_ink"], total_covered=cres["total_covered"],
                            per_component=cres["per_component"])
        # QA image of uncovered-by-fixed-measure ink
        qa = auth_rgb[y0:y0 + h, x0:x0 + w].copy()
        qa[cres["uncovered_mask"]] = [0, 255, 0] if colour == "red" else [0, 200, 255]
        Image.fromarray(qa).save(str(OUT / f"{pid}_{colour}_uncovered_QA.png"))

    def serialize_components(components):
        out = []
        for c in components:
            out.append(dict(
                component_id=c["component_id"], size_px=c["size_px"], bbox_diag_px=c["bbox_diag_px"],
                likely_blob=c["likely_blob"],
                main_poly_panel=[[float(p[0]), float(p[1])] for p in c["main_poly"]],
                main_poly_native=poly_to_native(c["main_poly"], nb, up),
                branches=[dict(poly_panel=[[float(p[0]), float(p[1])] for p in b["poly"]],
                                poly_native=poly_to_native(b["poly"], nb, up))
                          for b in c["branches"]],
            ))
        return out

    result = dict(
        id=pid, sheet=entry["sheet"], region=entry["region"], native_bbox=nb, upsample=up,
        pristine_sha256=entry["sha256"], painted_file=MARKED_FILES[pid],
        registration=res["registration"],
        red=dict(n_components=res["red"]["n_components"], n_branches=res["red"]["n_branches"],
                  coverage_fixed=res["red"]["coverage"]["share_within_1px"],
                  coverage_fixed3=res["red"]["coverage"]["share_within_3px"],
                  coverage_v2=cov["red"]["share"], n_drawn_px=res["red"]["coverage"]["n_drawn_px"],
                  components=serialize_components(res["red"]["components"])),
        orange=dict(n_components=res["orange"]["n_components"], n_branches=res["orange"]["n_branches"],
                    coverage_fixed=res["orange"]["coverage"]["share_within_1px"],
                    coverage_fixed3=res["orange"]["coverage"]["share_within_3px"],
                    coverage_v2=cov["orange"]["share"], n_drawn_px=res["orange"]["coverage"]["n_drawn_px"],
                    components=serialize_components(res["orange"]["components"])),
    )
    out_path = OUT / f"{pid}_extracted.json"
    out_path.write_text(json.dumps(result, indent=1), encoding="utf-8")
    return dict(id=pid, red_components=res["red"]["n_components"], red_branches=res["red"]["n_branches"],
                red_cov_fixed1=res["red"]["coverage"]["share_within_1px"], red_cov_v2=cov["red"]["share"],
                orange_components=res["orange"]["n_components"], orange_branches=res["orange"]["n_branches"],
                orange_cov_fixed1=res["orange"]["coverage"]["share_within_1px"], orange_cov_v2=cov["orange"]["share"],
                stray_px_outside_panel=res["registration"]["stray_px_outside_panel"],
                changed_px=res["registration"]["changed_px"])


def summarize_from_json(pid):
    d = json.loads((OUT / f"{pid}_extracted.json").read_text(encoding="utf-8"))
    return dict(id=pid, red_components=d["red"]["n_components"], red_branches=d["red"]["n_branches"],
                red_cov_fixed1=d["red"]["coverage_fixed"], red_cov_v2=d["red"]["coverage_v2"],
                orange_components=d["orange"]["n_components"], orange_branches=d["orange"]["n_branches"],
                orange_cov_fixed1=d["orange"]["coverage_fixed"], orange_cov_v2=d["orange"]["coverage_v2"],
                stray_px_outside_panel=d["registration"]["stray_px_outside_panel"],
                changed_px=d["registration"]["changed_px"])


def main():
    reg = json.loads((RETURNS / "REGISTRY_merged.json").read_text(encoding="utf-8"))
    summary = []
    for entry in reg:
        pid = entry["id"]
        if (OUT / f"{pid}_extracted.json").exists():
            print("skip (already done)", pid, flush=True)
            summary.append(summarize_from_json(pid))
            continue
        print("processing", pid, "...", flush=True)
        s = process_plate(entry)
        summary.append(s)
        print("  ", s, flush=True)
        (OUT / "extraction_summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    (OUT / "extraction_summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    print("DONE", len(summary), "plates")


if __name__ == "__main__":
    main()
