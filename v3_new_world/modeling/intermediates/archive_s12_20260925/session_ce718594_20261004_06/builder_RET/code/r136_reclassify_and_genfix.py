"""Single combined pass over control_LPF-b1_full.json (loaded ONCE, this host segfaults on repeated large reads):
1. Reclassify the existing lp_lake_trim/lp_lake_flag entries into lake_draining / channel_bank semantics, using the
   r136 per-lake accounting (lake 1 = Carrand Sea system's northern arm, confirmed 30 authored features within 3km;
   no channel component could be matched -- see report).
2. Lake-aware generation fix: for every GENERATED (non-authored_stroke) feature whose centreline enters cls 2
   (lake) or cls 3 (channel) ANYWHERE (not just the endpoint test lp_lake_trim.py used), trim back to the last
   safe (non-water) point, or drop it entirely if that leaves < 2 points or no land-side portion at all. Generated
   features must not route into water -- only authored strokes are allowed to address a shoreline.
"""
import json
from pathlib import Path

import numpy as np

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
CONTROLS = RET / "controls"

part = np.load(RF / "partition_20260924_v17d_lp" / "lp_partition.npz")
cls = part["cls"]
lake_id_arr = part["lake_id"]
H, W = cls.shape
LAKE_NAMES = {1: "Carrand Sea system (Carrand/Wuran/Osul)", 2: "Huira Lasa", 3: "Lake Saral",
              4: "Lake Lantyr", 5: "Dainbalu Lake"}

def robust_load(path, attempts=8):
    last_err = None
    for _ in range(attempts):
        try:
            with open(path, "r", encoding="utf-8") as fh:
                return json.loads(fh.read())
        except json.JSONDecodeError as e:
            last_err = e
    raise last_err


control_path = CONTROLS / "control_LPF-b1_full.json"
control = robust_load(control_path)


def water_cls_at(y, x):
    iy, ix = int(round(y)), int(round(x))
    if 0 <= iy < H and 0 <= ix < W:
        c = cls[iy, ix]
        return int(c) if c in (2, 3) else 0
    return 0


def lake_id_at(y, x):
    iy, ix = int(round(y)), int(round(x))
    if 0 <= iy < H and 0 <= ix < W:
        return int(lake_id_arr[iy, ix])
    return 0


# --- 1. reclassify existing lp_lake_flags / per-feature lp_lake_trim / lp_lake_flag entries ---
n_reclassified_draining, n_reclassified_channel_flagged = 0, 0
by_id = {f["id"]: f for f in control["features"]}
for flag in control.get("lp_lake_flags", []):
    f = by_id.get(flag["id"])
    if f is None:
        continue
    poly = f["centreline_native"]
    # which lake (if any) does either endpoint touch/approach
    lid0 = lake_id_at(poly[0]["y"], poly[0]["x"])
    lid1 = lake_id_at(poly[-1]["y"], poly[-1]["x"])
    lid = lid0 if lid0 else lid1
    if lid:
        f["lake_draining"] = True
        f["lake_id"] = lid
        f["lake_name"] = LAKE_NAMES.get(lid, f"lake {lid}")
        f["draining_note"] = ("[PROPOSED reclassification, R135/R136 follow-up] this is a lake-draining valley: "
                               "the stroke correctly runs from upland down to the lake shore; its trim/flag record "
                               "below is kept for audit, not treated as a defect.")
        n_reclassified_draining += 1
    else:
        # not a lake endpoint after all (e.g. a mid-crossing) -- leave as a plain flag, but note the channel
        # could not be identified near the marked strokes (see report); no channel_bank tag applied here.
        f["channel_or_other_water_note"] = ("Touches cls2/3 water but not at a recognised lake endpoint; the "
                                             "'waterfall channel' (cls==3) could not be matched to any feature "
                                             "within 1,700+ km of the marked strokes -- see report. Left as a "
                                             "plain flag, not reclassified.")
        n_reclassified_channel_flagged += 1
    # keep the original action/category fields (trim already applied where relevant) -- this is additive

print(f"reclassified as lake_draining: {n_reclassified_draining}; left as plain flag (no lake endpoint found): {n_reclassified_channel_flagged}")

# --- 2. lake-aware generation fix: scan every GENERATED feature's FULL centreline (not just endpoints) ---
dropped, trimmed, untouched_generated = [], [], 0
new_features = []
for f in control["features"]:
    if f.get("tier") == "authored_stroke":
        new_features.append(f)
        continue
    poly = f["centreline_native"]
    water_flags = [water_cls_at(p["y"], p["x"]) != 0 for p in poly]
    if not any(water_flags):
        new_features.append(f)
        untouched_generated += 1
        continue
    idxs = np.nonzero(water_flags)[0]
    first_w, last_w = int(idxs.min()), int(idxs.max())
    at_start, at_end = first_w == 0, last_w == len(poly) - 1
    if at_start and at_end and all(water_flags):
        dropped.append(f["id"])
        continue  # fully submerged generated feature -- drop
    # trim back to the longer land-side remainder, same rule lp_lake_trim.py used
    head, tail = poly[:first_w], poly[last_w + 1:]
    new_poly = head if len(head) >= len(tail) else tail
    if len(new_poly) < 2:
        dropped.append(f["id"])
        continue
    f["centreline_native"] = new_poly
    f["r136_generation_water_trim"] = dict(
        note="[PROPOSED, R136-4 lake-aware generation fix] generated feature re-trimmed to its land-side remainder; "
             "it is not an authored stroke and must not route into lake/channel water.",
        orig_len=len(poly), new_len=len(new_poly))
    trimmed.append(f["id"])
    new_features.append(f)

control["features"] = new_features
control["r136_generation_waterfix"] = dict(
    dropped_count=len(dropped), trimmed_count=len(trimmed), dropped_ids=dropped[:200],
    note="Full-centreline (not endpoint-only) lake/channel crossing check over every GENERATED (non-authored) "
         "feature; " + str(len(dropped)) + " dropped (fully submerged or left <2 pts after trim), " +
         str(len(trimmed)) + " trimmed to their land-side remainder.")
print(f"generated features: dropped={len(dropped)} trimmed={len(trimmed)} untouched={untouched_generated}")

backup_path = CONTROLS / "control_LPF-b1_full_PRER136RECLASS.json"
# (the PRER136LAKES backup from the accounting script, taken before this edit, already preserves pre-state)
control_path.write_text(json.dumps(control, indent=1), encoding="utf-8")
print("wrote updated control, n_features now:", len(control["features"]))
