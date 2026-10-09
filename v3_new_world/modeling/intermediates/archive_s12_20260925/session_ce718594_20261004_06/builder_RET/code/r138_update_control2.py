"""R138 refinement: replace lake_basin_raise's bbox-only extent with the rasterized true-interior polygon+mask,
and record Saral's measured current level."""
import json
import shutil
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


interior = json.loads((RET / "code" / "r138_circle_interior_result.json").read_text(encoding="utf-8"))

control_path = CONTROLS / "control_LPF-b1_full.json"
shutil.copy(control_path, CONTROLS / "control_LPF-b1_full_PRER138INTERIOR.json")
control = robust_load(control_path)

raise_obj = control["lake_basin_raise"]
old_bbox = raise_obj["raise_extent_native_bbox"]
raise_obj["raise_extent_TRUE_INTERIOR"] = dict(
    note="[REFINEMENT] replaces the bbox-only extent below with the rasterized true interior of the author's "
         "hand-drawn red circle: extracted the red stroke (loose anti-alias-tolerant hue threshold), morphological "
         "close (9x9, 2 iters) to join the hand-drawn gaps, binary_fill_holes for the interior, inverted through "
         "the calibrated ledger-pixel -> LP-native affine (composed from the same two-corner correspondence used "
         "for the bbox -- both transforms are axis-aligned so the composition is itself affine, no new error "
         "introduced by this step).",
    area_km2=round(interior["area_km2"], 0),
    old_bbox_area_km2=round(interior["bbox_area_km2_OLD"], 0),
    area_fraction_of_bbox=round(interior["area_km2"] / interior["bbox_area_km2_OLD"], 3),
    native_mask_bbox=interior["native_mask_bbox"],
    native_mask_shape=interior["native_mask_shape"],
    native_mask_file="builder_RET/code/r138_raise_mask_native.npy (boolean array, shape native_mask_shape, "
                     "origin at native_mask_bbox y0/x0 -- True = inside the author's circled interior)",
    polygon_native_simplified_200pt=interior["polygon_native_sample"],
    lake_membership_fraction_inside=interior["lake_membership_fraction_inside"],
    membership_confirmed="Lake 1 (Carrand) 100% inside, Lake 3 (Saral) 100% inside, lakes 2/4/5 0% inside -- the "
                         "'four lakes' membership holds with the TRUE interior (even cleaner than the bbox check: "
                         "100.0%/100.0%/0.0%/0.0%/0.0%, no partial/ambiguous lakes).",
)
raise_obj["raise_extent_native_bbox_SUPERSEDED"] = old_bbox
raise_obj.pop("raise_extent_native_bbox", None)
raise_obj["raise_rule"] = raise_obj["raise_rule"].replace(
    "Saral's own current level was not measured this round -- flagged for the chain to check).",
    f"Saral's own current level MEASURED this round: {interior['saral_level_m']:.1f}m (flat, same method as "
    f"Carrand) -- implied raise +{500 - interior['saral_level_m']:.1f}m, vs Carrand's implied +"
    f"{500 - 84.5:.1f}m).")

control["lake_basin_raise"] = raise_obj

# Saral-draining features: none currently exist in the control (all 37 lake-mouth features are Carrand/lake_id=1);
# record Saral's level for completeness per the instruction, in case any exist or are added later
n_saral_tagged = 0
for f in control["features"]:
    c2 = f.get("r136_2c")
    if c2 and "lake 3" in str(c2.get("receiving_kind", "")).lower():
        c2["receiving_level_m_baseline_current"] = interior["saral_level_m"]
        n_saral_tagged += 1
print(f"Saral-draining features found and tagged with measured level: {n_saral_tagged} "
      f"(0 expected -- no authored stroke currently addresses Saral directly; its level is recorded in "
      f"lake_basin_raise for the chain regardless)")

control["r138_saral_level_measurement"] = dict(
    level_m=interior["saral_level_m"], method="median of baseline (lp_lem.npy) sampled over lake_id==3's full "
    "pixel mask, same method as Carrand's 84.5m -- flat (p10==p90==287.4m, confirming it's a lake surface).",
    n_saral_draining_features_found=n_saral_tagged)

control_path.write_text(json.dumps(control, indent=1), encoding="utf-8")
print("wrote refined lake_basin_raise (true interior) + Saral level to control")
print(f"\nSaral current level: {interior['saral_level_m']:.1f}m; implied raise +{500-interior['saral_level_m']:.1f}m")
print(f"true interior area: {interior['area_km2']:,.0f} km^2 ({interior['area_km2']/interior['bbox_area_km2_OLD']:.1%} of the old bbox)")
