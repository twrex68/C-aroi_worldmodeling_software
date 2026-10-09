"""S13 W0.5 proof 1 -- author ONE trunk valley + ONE divide segment as a control JSON.
All calibration choices are labelled [PROPOSED]; nothing here overrides an author ruling.
Writes control_design.json in this workspace.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
import cearoi_s12_sheet_geom_v3 as G3

HERE = Path(__file__).parent
SLUG = "ela_tarem"
Y0C, X0C = 7186, 3691  # core origin (native, global)

g = G3.sheet_geom(SLUG)


def ll(y_local, x_local):
    gy, gx = Y0C + y_local, X0C + x_local
    lat, lon = g.latlon(np.array([float(gy)]), np.array([float(gx)]))
    return dict(y=gy, x=gx, lat=round(float(lat[0]), 5), lon=round(float(lon[0]), 5))


# ---- control points, native CORE-local (y, x); converted to global native cells + lat/lon below ----------------
trunk_local = [(360, 236), (320, 221), (280, 206)]       # mouth -> junction -> inland end
trib_local = [(300, 140), (320, 221)]                     # head -> junction (joins the trunk's own junction point)
divide_local = [(300, 320), (260, 305)]                   # a separate ridge segment, well clear of the valley

design = {
    "schema": "cearoi_s13_control_design_v1",
    "purpose": "S13 W0.5 proof 1 (plan r2 Sec4.1/Sec5.0, Appendix A1): ONE drawn trunk valley + ONE tributary + ONE "
               "divide segment, authored by the builder as a stand-in for a designer's pre-drawn feature, to measure "
               "its survival through l3_mountain_lem_v41's transient pre-raise and the downstream Stage E/Stage I "
               "passes. Every numeric choice below not already fixed by the question (the formula/line cited in the "
               "brief) is labelled [PROPOSED] -- a calibration guess for the author to accept, reject or retune, "
               "never a ruling.",
    "sheet": SLUG,
    "window": {"core": {"y0": 7186, "x0": 3691, "h": 400, "w": 400},
               "context": {"y0": 6556, "x0": 2365, "h": 1297, "w": 1968}},
    "placement_note": "placed inside the CORE, in the upl_type==1 (R94 fjord-plateau) belt where the m1 full-sheet "
                       "driver run (mountain_lem_20261003_m1_ela_tarem) shows a fine E-W comb/streak texture on the "
                       "fitted and raw surfaces alike (see m1_core_hp_texture.png, directional-coherence probe "
                       "look_streaks.py); the trunk runs oblique to the streak direction (mostly N-S, using the "
                       "window's large 1.93 km row step vs 0.62-0.76 km column step) so it crosses the grid-comb "
                       "rather than riding along it -- a harder, more realistic test than a valley drawn parallel "
                       "to the artifact.",
    "geometry_note": "step_at() at this window is purely diagonal (gxy=gyx=0: no shear in the local affine fit): row "
                      "step is a latitude-constant 1.9340 km; column step varies slowly with row (0.756 km at the "
                      "core's north edge to 0.624 km at its south edge, cos(lat)-like compression). Lengths and "
                      "widths below are computed with this per-row anisotropic scale, not a flat km/cell.",
    "features": [
        {
            "id": "trunk_valley_1",
            "kind": "trunk_valley",
            "process": "fjord_glacial",
            "process_note": "[PROPOSED label, not a field edit] this reach sits in family=8 (fjord family, 112,287 "
                             "of the core's 129,877 plain cells), already an ice-source family per l3_glacial_v5's "
                             "own rule (family 8 or 17) -- Stage E's D8 trunk/trough logic will find and sculpt "
                             "whatever channel exists here on physical merit; nothing is hand-flagged for Stage E.",
            "centreline_native": [ll(*p) for p in trunk_local],
            "centreline_core_local": [{"y": p[0], "x": p[1]} for p in trunk_local],
            "stations": [
                {"frac": 0.0, "label": "mouth", "width_km": 6.0},
                {"frac": 0.5, "label": "junction (with tributary_1)", "width_km": 4.0},
                {"frac": 1.0, "label": "inland end", "width_km": 3.0},
            ],
            "stations_note": "[PROPOSED] widths per the brief's example (trunk 6/4/3 km); linear interpolation "
                              "of width by along-centreline arc-length fraction between stations.",
            "floor_depth_m_below_local_upland": 300.0,
            "floor_depth_note": "[PROPOSED] 'local upland' = the UNEDITED z_start gaussian-smoothed at the "
                                 "driver's own UPL_BG_KM = 30 km scale (l3_mountain_lem_v41.py line ~252: "
                                 "UPL_BG_KM, LONE_BG_KM = 30.0, 10.0), the same background the driver itself uses "
                                 "for the upland 'shape' term -- reused here for consistency, not re-derived. "
                                 "floor_target(y,x) = local_upland(y,x) - 300 (NOT clamped at 0: z_start pre-raise "
                                 "is a model-internal scalar fed into pre = zs + max(upeak-zs,0)*q1, not itself a "
                                 "sea-level-referenced elevation, so it is left free to go negative where the "
                                 "unedited background has under 300 m of local relief -- this is the literal, "
                                 "undefended designer edit the question asks to trace through the pipeline, not a "
                                 "pre-compensated one). delta_z(y,x) = w(d) * min(floor_target(y,x) - z_start0(y,x), 0) "
                                 "so the corridor only ever LOWERS the recorded z_start.",
            "lateral_profile": "raised cosine (Hann) bell: w(d) = 0.5*(1+cos(pi*d/halfwidth)) for d<=halfwidth else "
                                "0, d = perpendicular physical distance (km) to the nearest centreline sample; "
                                "delta_z(y,x) = w(d) * min(floor_target(y,x) - z_start0(y,x), 0)",
            "length_km_measured": None,
            "arc_fraction_of_full_core_diag": None,
        },
        {
            "id": "tributary_1",
            "kind": "tributary_valley",
            "process": "fjord_glacial",
            "joins": "trunk_valley_1",
            "junction_frac_along_trunk": 0.5,
            "centreline_native": [ll(*p) for p in trib_local],
            "centreline_core_local": [{"y": p[0], "x": p[1]} for p in trib_local],
            "stations": [
                {"frac": 0.0, "label": "head", "width_km": 2.0},
                {"frac": 0.5, "label": "mid", "width_km": 2.0},
                {"frac": 1.0, "label": "junction (confluence with trunk_valley_1)", "width_km": 3.0},
            ],
            "stations_note": "[PROPOSED] the brief gives '3/2/2'; read mouth(confluence)-first as the trunk's own "
                              "'6/4/3' is read, so frac=1 (the confluence, the tributary's 'mouth') takes the wide "
                              "end (3 km), narrowing upstream to the head (2 km); frac is measured head(0) -> "
                              "confluence(1).",
            "floor_depth_m_below_local_upland": 300.0,
            "floor_depth_note": "same rule as trunk_valley_1; at the shared confluence pixel both features read "
                                 "the identical local_upland(y,x), so their floor targets agree there by "
                                 "construction (the measurement script checks this: junction bed monotonicity).",
            "lateral_profile": "same raised-cosine rule as trunk_valley_1",
        },
        {
            "id": "divide_1",
            "kind": "divide_segment",
            "process": "fjord_glacial",
            "process_note": "a ridge/interfluve, not a trough; no glacial trough logic applies to it directly, but "
                             "it sits in the same fjord-family belt and is scored for crest retention through the "
                             "same stages.",
            "centreline_native": [ll(*p) for p in divide_local],
            "centreline_core_local": [{"y": p[0], "x": p[1]} for p in divide_local],
            "crest_width_km": 4.0,
            "crest_width_note": "[PROPOSED] the brief gives only a crest BAND height (+150 m), not a width; 4 km "
                                  "chosen as a 'ridge crest' scale consistent with the trunk's narrowest (head) "
                                  "width (3 km) -- a crest should not be wider than the valley it stands apart from.",
            "stations": [
                {"frac": 0.0, "label": "start", "width_km": 4.0},
                {"frac": 1.0, "label": "end", "width_km": 4.0},
            ],
            "crest_band_m_above_local_upland": 150.0,
            "crest_band_note": "[PROPOSED] 'local upland' defined identically to the valley's (UPL_BG_KM=30 km "
                                 "gaussian of the unedited z_start). crest_target(y,x) = local_upland(y,x) + 150; "
                                 "delta_z(y,x) = w(d) * max(crest_target(y,x) - z_start0(y,x), 0) (only ever RAISES).",
            "lateral_profile": "same raised-cosine rule, using crest_width_km as the (constant) width.",
            "separation_note": "kept >= 60 cells (>= ~37 km in x) from the valley/tributary corridors by "
                                 "placement so the two never overlap; the rasterizer additionally asserts zero "
                                 "pixel overlap between the valley mask and the divide mask.",
        },
    ],
    "exclusions": {
        "rule": "never touch (delta forced to 0, z_start left bit-exact) on: field['protect']==True cells (this "
                "window's protect is exactly the ocean mask), any cls in {0 ocean, 1 fjord-water, 2 lake}, and "
                "cls in {4 range, 5 lone} (drawn stamps). cls 6 hill and 7/8/9/11/12 are eligible.",
    },
    "min_requirements_check": {
        "trunk_length_km_min": 120.0,
        "divide_length_km_min": 60.0,
        "junction_fraction_range": [0.40, 0.60],
    },
}

out = HERE / "control_design.json"
out.write_text(json.dumps(design, indent=1), encoding="utf-8")
print("wrote", out)
for feat in design["features"]:
    print(feat["id"], [ (p["y"], p["x"]) for p in feat["centreline_native"] ])
