"""R138: build r138_falls_create (replacing r137_channel_create), lake_basin_raise, and update the 30 lake-draining
strokes' receiving_level_m to the design (>=500m) reading. All record-only, chain-input directives -- nothing
carved or raised in any preview by hand.
"""
import json
from pathlib import Path

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
CONTROLS = RET / "controls"


def robust_load(path, attempts=8):
    last_err = None
    for _ in range(attempts):
        try:
            with open(path, "r", encoding="utf-8") as fh:
                return json.loads(fh.read())
        except json.JSONDecodeError as e:
            last_err = e
    raise last_err


box_reg = json.loads((RET / "code" / "r138_yellow_box_registration.json").read_text(encoding="utf-8"))
circle_reg = json.loads((RET / "code" / "r138_red_circle_registration.json").read_text(encoding="utf-8"))

control_path = CONTROLS / "control_LPF-b1_full.json"
import shutil
shutil.copy(control_path, CONTROLS / "control_LPF-b1_full_PRER138.json")
control = robust_load(control_path)

nb = box_reg["native_bbox"]
falls_course = [
    dict(y=nb["y0"], x=(nb["x0"] + nb["x1"]) / 2, label="channel above falls (head)"),
    dict(y=(nb["y0"] + nb["y1"]) / 2, x=(nb["x0"] + nb["x1"]) / 2, label="mid-falls"),
    dict(y=nb["y1"], x=(nb["x0"] + nb["x1"]) / 2, label="falls foot / sea level"),
]
STEP_COUNT = 4  # [PROPOSED] within the author's 3-6 range
TOTAL_DROP_M = 400.0
# [PROPOSED] uneven dramatic steps within 40-150m each, summing to 400m: e.g. 150,120,80,50
STEP_DROPS = [150.0, 120.0, 80.0, 50.0]
assert len(STEP_DROPS) == STEP_COUNT and abs(sum(STEP_DROPS) - TOTAL_DROP_M) < 1e-6

r138_falls_create = dict(
    status="PROPOSED, record-only -- NOT applied to any terrain/mask; supersedes r137_channel_create",
    supersedes="r137_channel_create (the 8.18km crossing-at-the-pinch course) -- that site is WRONG per R138: the "
               "author's yellow box gives a different, authoritative location further along the coast; the ~8km "
               "retaining strip r137 found is an ARTIFACT of earlier freshwater-retention modeling, not canon "
               "geography, and its removal is part of this falls construction.",
    registration=dict(source_image="session images\\2.webp", staged_plate_sha256_candidates=["34e3d098...", "3a8adb97..."],
                       matched_plate_sha256="3a8adb97a59007f23a292fa1c34f507332da4adacba420ac06252efd18f0c9f8",
                       matched_plate="PLATE_LP_east_confirmation.png (mouth-extension round)",
                       panel="AFTER", preview_to_fullres_scale=4.034,
                       native_bbox=nb, method="panel-transform inversion: preview px -> full-res canvas px -> "
                                              "east sub-window local px -> native sheet coords, via the exact "
                                              "offsets make_confirmation_plate.py's _render()/make_plate() use"),
    course_native=falls_course,
    width_km=4.0,
    width_note="[PROPOSED] unchanged from r137 (4km); the yellow box's own native extent is "
               f"~{nb['x1']-nb['x0']:.0f} x {nb['y1']-nb['y0']:.0f} native cells, consistent with a falls zone "
               "this width or a bit narrower -- 4km kept as the prior standing proposal, not re-derived from the "
               "box's exact shape (the box is a rough location mark, not a precise outline, per its freehand look).",
    total_drop_m=TOTAL_DROP_M,
    n_steps=STEP_COUNT,
    step_drops_m=STEP_DROPS,
    steps_note="[PROPOSED] 4 steps (within the ruled 3-6 range), individual drops 150/120/80/50m (within the ruled "
               "40-150m band), each with a plunge pool -- 'several dramatic falls', not a smooth ramp. Order "
               "(steepest first, easing toward the sea) is a judgement call, not derived from any source.",
    semantics="the falls proper: channel-above-falls level -> 0m (sea) in stepped drops with plunge pools. "
             "Retaining-strip artifact flagged for removal by the chain (the ~6-8km plain strip r137 found).",
    retaining_strip_artifact=dict(native_bbox=dict(y0=1542, y1=1590, x0=4549, x1=4562),
                                   note="r137's originally-identified ~8km lake-to-sea plain strip (cls=12) -- "
                                        "R138 confirms this is a freshwater-retention modeling ARTIFACT, not canon "
                                        "geography. Recorded here so the chain removes/ignores it rather than "
                                        "treating it as a real landform."),
)
control["r138_falls_create"] = r138_falls_create
control.pop("r137_channel_create", None)  # superseded; kept only in the PRER138 backup and the report

cb = circle_reg["lp_native_bbox"]
lake_basin_raise = dict(
    status="PROPOSED, record-only, CHAIN-INPUT DIRECTIVE -- nothing carved/raised in any preview by hand",
    registration=dict(source_image="session images\\3.webp",
                      staged_plate="Review/overlays and ai output/S13_routing/4 lake system.png",
                      method="pixel->lat/lon via the ledger plate's own gridlines (20E@x164, 100E@x1354; "
                             "80N@y177, 0N@y1373), then lat/lon->LP native via the sheet's own refit affine "
                             "transform (rf1/c1/refit_drymatched_20260918/lp/candidate_transform.json, "
                             "axis-aligned, lat(y)=81.6445-0.012243*y, lon(x)=17.2889+0.012311*x)",
                      circle_lonlat=circle_reg["circle_lonlat"], native_bbox=cb),
    four_lake_system=dict(
        lake_1="Carrand Sea system (Carrand/Wuran/Osul, lake_id=1, one connected body, current level 84.5m)",
        lake_3="Lake Saral (lake_id=3, current level unmeasured this round, native bbox y2284-2562/x2183-2532)",
        note="Cross-checked: of the partition's 5 named lake bodies, ONLY lake_id 1 and 3 fall inside the "
             "registered circle (lake_id 2/4/5 are outside) -- 'Carrand+Wuran+Osul' (3 names, 1 connected body) "
             "+ 'Saral' = the author's FOUR lakes. Saral is the 'western lake joined by the mapped lake-to-lake "
             "channel' the ruling names -- that channel is the real cls=3 component found earlier (10,835px, "
             "native y2127-2345/x2431-3243), previously mis-investigated as a candidate for the NE sea outlet; "
             "R138 clarifies its true role as the INTER-LAKE channel within this 4-lake system."),
    raise_extent_native_bbox=cb,
    raise_rule="lake surfaces AND their surrounding plains raised to >=500m above sea level, wherever the current "
               "baseline sits lower (current main lake = 84.5m, so a ~+415m raise is implied there; Saral's own "
               "current level was not measured this round -- flagged for the chain to check).",
    staircase_rule="the R12 staircase between the lakes (and the inter-lake channel) is RE-DERIVED entirely above "
                   "the new 500m floor -- not simply shifted by a constant offset, since the lakes' relative "
                   "levels/the staircase steps are not re-measured this round (chain-time task).",
    downstream_connection="the channel from the lakes (now >=500m) descends to the falls head (r138_falls_create's "
                          "course start), then the ~400m stepped falls to sea level.",
)
control["lake_basin_raise"] = lake_basin_raise

# 30 lake-draining strokes: update receiving_level_m to the design reading, keep 84.5 as baseline_current
n_updated = 0
for f in control["features"]:
    if f.get("lake_draining") or (f.get("r136_2c", {}).get("receiving_kind", "").find("LAKE") >= 0):
        c2 = f.get("r136_2c")
        if c2 is not None:
            c2["receiving_level_m_baseline_current"] = c2.get("receiving_level_m")
            c2["receiving_level_m"] = "design >=500m, resolve actual at chain time (R138)"
            n_updated += 1
    # also catch the lake_draining-tagged authored strokes (may not all have had r136_2c lake receiving_kind text)
    if f.get("lake_draining") and f.get("r136_2c") is None:
        pass

print(f"updated receiving_level_m (design >=500m) on {n_updated} lake-mouth features")
control["r138_receiving_level_update"] = dict(n_updated=n_updated,
    note="Every feature whose r136_2c receiving_kind referenced a LAKE got receiving_level_m replaced with the "
         "string 'design >=500m, resolve actual at chain time (R138)'; the prior numeric value (e.g. 84.5 for "
         "Lake 1) is preserved under receiving_level_m_baseline_current for reference. mouth_abs_elevation_m and "
         "mouth_depth_below_receiving_m are UNCHANGED (still computed against the baseline-current level) -- the "
         "chain must recompute these once actual post-raise levels are resolved; flagged, not silently redone here.")

control_path.write_text(json.dumps(control, indent=1), encoding="utf-8")
print("wrote r138_falls_create, lake_basin_raise, and receiving_level_m updates to control")
