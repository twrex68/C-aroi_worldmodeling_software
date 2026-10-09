"""R135-3: attach the detected yellow clear-sea boxes to the LP control as r135_clear_sea_boxes. 3 distinct boxes
were found (LP-F2; LP-F4/F5 near-duplicate at the seam, merged into one; LP-F5's second box) against the author's
'two sections' -- FLAGGED, not merged/guessed away, per the brief's explicit instruction."""
import json
from pathlib import Path

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
CONTROLS = RET / "controls"

raw = json.loads((RET / "code" / "yellow_squares_raw.json").read_text(encoding="utf-8"))
lp2 = raw[0]["native_bbox"]
f4 = raw[1]["native_bbox"]; f5a = raw[2]["native_bbox"]
merged = dict(y0=min(f4["y0"], f5a["y0"]), y1=max(f4["y1"], f5a["y1"]),
              x0=min(f4["x0"], f5a["x0"]), x1=max(f4["x1"], f5a["x1"]))
lp5b = raw[3]["native_bbox"]

boxes = [
    dict(label="box A (LP-F2)", source_plates=["LP-F2"], native_bbox=lp2),
    dict(label="box B (LP-F4/F5 seam, merged near-duplicate detection)", source_plates=["LP-F4", "LP-F5"], native_bbox=merged),
    dict(label="box C (LP-F5, second mark)", source_plates=["LP-F5"], native_bbox=lp5b),
]

control_path = CONTROLS / "control_LPF-b1_full.json"
control = json.loads(control_path.read_text(encoding="utf-8"))
control["r135_clear_sea_boxes"] = boxes
control["r135_clear_sea_note"] = ("3 spatially distinct yellow-marked boxes were detected but the author said "
                                   "TWO sections -- FLAGGED per the brief's instruction, not merged or discarded "
                                   "by guess. Box B is a confident merge of near-identical detections on LP-F4 and "
                                   "LP-F5 (their bboxes differ by <1.5 native cells, clearly the same physical "
                                   "mark seen from both sides of the seam). Boxes A and C are genuinely separate "
                                   "locations (far apart) and were NOT merged with each other or with B.")
control_path.write_text(json.dumps(control, indent=1), encoding="utf-8")
print("attached", len(boxes), "clear_sea boxes to", control_path.name)
for b in boxes:
    print(" ", b)
