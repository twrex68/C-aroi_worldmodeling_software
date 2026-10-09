"""Apply the forensic conclusion: keep 2 real clear-sea boxes (A, B), drop C as copy-paste-affected residue.
Evidence (forensics_clear_sea.py/2/3/4, correlation numbers below) -- see r135_clear_sea_note for the writeup.
"""
import json
from pathlib import Path

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
CONTROLS = RET / "controls"
control_path = CONTROLS / "control_LPF-b1_full.json"
backup_path = CONTROLS / "control_LPF-b1_full_PRECLEARSEAFORENSICS.json"
backup_path.write_text(control_path.read_text(encoding="utf-8"), encoding="utf-8")

control = json.loads(control_path.read_text(encoding="utf-8"))

raw = json.loads((RET / "code" / "yellow_squares_raw.json").read_text(encoding="utf-8"))
lp2 = raw[0]["native_bbox"]
f4 = raw[1]["native_bbox"]; f5a = raw[2]["native_bbox"]
merged = dict(y0=min(f4["y0"], f5a["y0"]), y1=max(f4["y1"], f5a["y1"]),
              x0=min(f4["x0"], f5a["x0"]), x1=max(f4["x1"], f5a["x1"]))

boxes = [
    dict(label="box A (LP-F2) -- REAL", source_plates=["LP-F2"], native_bbox=lp2,
         forensic_ssd_at_own_location=51.66,
         forensic_note="Best match anywhere in LP-F2's own pristine is at its own native location (delta 0); "
                        "SSD/px=51.66, matching the clean baseline for a genuinely hand-marked box on its own correct terrain."),
    dict(label="box B (authored on LP-F4; its LP-F5 appearance is copy-paste residue) -- REAL (one spot)",
         source_plates=["LP-F4", "LP-F5"], native_bbox=merged,
         forensic_ssd_own_plate_F4=5.11, forensic_ssd_own_plate_F5=340.06,
         forensic_ssd_F5_vs_F4_pristine_at_matched_source=52.99,
         forensic_note="On LP-F4, this box's surrounding terrain matches LP-F4's own pristine almost perfectly "
                        "(terrain-diff mean=5.11, only 1.95% of non-yellow pixels changed) -- genuinely drawn there. "
                        "On LP-F5, the SAME location's surrounding terrain does NOT match LP-F5's own pristine "
                        "(terrain-diff mean=19.07-28.08 depending on method, 14-16% of pixels changed) -- but a full-image "
                        "template search over LP-F4's pristine finds a near-pixel-perfect match (SSD/px=52.99, matching "
                        "the ~52 clean-mark baseline) at native coords (231.5, 6307.0), i.e. the SAME real-world location "
                        "(LP-F5's own native box was (230.0, 6307.0) -- under 1.5 cells apart). Side-by-side crop "
                        "(forensics_crops/FINAL_B_sidebyside.png) shows the coastline bump, dotted-coast pattern and "
                        "grid lines aligning pixel-for-pixel between LP-F5-marked and LP-F4-pristine at that spot -- "
                        "this is a literal copy of LP-F4's rendered content into LP-F5, consistent with the author's "
                        "account of copying a section between plates to line up fjords at the F4/F5 crossover. The box "
                        "is ONE real authored mark (drawn on F4); its F5 twin is paste residue, not a second real mark."),
]

note = (
    "RESOLVED after the author's clarification (verbatim: 'there's three boxes marking two spots, I copied a "
    "section from one to the other to line up fjords at the plate crossover'): forensic image comparison (SSD "
    "template-matching, see builder_RET/code/forensics_clear_sea*.py and forensics_crops/) confirms TWO real "
    "sections -- box A and box B below -- and identifies the THIRD detection ('box C', formerly at native bbox "
    "y 989.0-1025.5, x 6666.0-6698.0 on LP-F5 only) as NOT matching the clean-genuine-mark signature: its "
    "surrounding terrain differs from LP-F5's own pristine by 14-16% of pixels (vs <2% for the two confirmed-genuine "
    "boxes), and an exhaustive full-image template search across LP-F3, LP-F4 and LP-F5's own pristine AND marked "
    "renderings (excluding its own neighbourhood) found no better match anywhere (best alternative SSD/px=945-1153, "
    "20x worse than the ~52 clean-mark baseline) -- i.e. it shows the same 'terrain doesn't match its own plate' "
    "anomaly as box B's confirmed-residue F5 appearance, but its specific paste source could not be pinned down "
    "within the available plate renders (possibly copied from the author's live map view rather than from one of "
    "these exported plates). Combined with the author's count of exactly two real spots, and boxes A and B both "
    "independently confirmed genuine by the SSD test, box C is excluded as the residue by elimination plus its own "
    "anomalous-terrain signature. It has been REMOVED from r135_clear_sea_boxes. Full forensic numbers are on each "
    "surviving box above; the pre-forensics 3-box state is preserved at control_LPF-b1_full_PRECLEARSEAFORENSICS.json."
)

control["r135_clear_sea_boxes"] = boxes
control["r135_clear_sea_note"] = note
control["r135_clear_sea_removed_box_c"] = dict(
    native_bbox=raw[3]["native_bbox"], reason="anomalous terrain, no matching source found; excluded by elimination + forensic signature")
control_path.write_text(json.dumps(control, indent=1), encoding="utf-8")
print("Updated control with", len(boxes), "clear_sea boxes (was 3, now 2)")
