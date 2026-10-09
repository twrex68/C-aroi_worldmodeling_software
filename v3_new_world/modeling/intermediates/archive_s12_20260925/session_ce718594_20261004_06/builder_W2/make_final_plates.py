"""S13 W2 STEP 3/final -- assemble the R117-2 author plates: one unpainted base + one overlay/carve/Norway plate
per layout (L1/L2/L3), with the measured metrics vs the Norway reference band printed on the plate.
Run AFTER run_carves.py (all three layouts) and finalize_extras.py (quiet_area/focal_form objects + design
metrics) have completed -- both touch control_<L>_full.json, so this reads it only after both are done to avoid
the read-modify-write race a concurrent run would create.
"""
import json

import numpy as np

import ws_common as C
import plate_lib as PL
import norway_panel as NP

OUT = C.WS
CAPTIONS_QUESTION = ("Which composition should govern the ET fjord district's valleys -- L1, L2 or L3? Sketch "
                      "corrections on the overlay if none fits.")
LAYOUT_BLURB = {
    "L1": "L1 -- few dominant trunks, broad quiet interfluves (authored spacing 90-160 km, CV 0.4; lengths "
          "150-250 km; 3-6 major tributaries each).",
    "L2": "L2 -- several unequal glacial systems, hanging tributaries, interrupted ridges (authored spacing "
          "40-90 km, CV 0.6; heavy-tailed lengths 40-200 km).",
    "L3": "L3 -- structural: trunks follow two local strikes (~30 deg / ~110 deg to the coast tangent) with "
          "dog-leg bends, one long coast-parallel interior trough, a less organized secondary net.",
}


def metrics_block(layout_id, design_metrics, norway, carve_summary, honesty):
    dm = design_metrics[layout_id]
    nw25 = norway["scales"]["25.0"]
    lines = [
        f"{layout_id} design metrics (FULL persistent design, all trunks -- not just the carved preview subset):",
        f"  trunks {dm['n_trunks']}  tributaries {dm['n_tribs']}  branching {dm['branching_tribs_per_trunk']} trib/trunk",
        f"  length km p10/p50/p90: {dm['length_km_p10']}/{dm['length_km_p50']}/{dm['length_km_p90']}",
        f"  quiet area: {dm['quiet_area_fraction']*100:.1f}% of district land (target {dm['quiet_area_target_range'][0]*100:.0f}-{dm['quiet_area_target_range'][1]*100:.0f}%)",
        f"Norway reference band (25km-generalized coast, same method): {nw25['n_heads']} mouths over {nw25['total_km']} km, "
        f"spacing mean {nw25['spacing_km']['mean']} km (CV {nw25['spacing_km']['cv']}, p10/50/90 "
        f"{nw25['spacing_km']['p10']}/{nw25['spacing_km']['p50']}/{nw25['spacing_km']['p90']})",
    ]
    if carve_summary:
        lines.append(f"Carve preview: {carve_summary['n_trunks_selected']}/{carve_summary['n_trunks_total']} "
                      f"trunks carved (+{carve_summary['n_tribs_carved']} of their tributaries), "
                      f"{carve_summary['n_runs']} v7 runs, {carve_summary['total_elapsed_s']}s elapsed, "
                      f"{carve_summary['touched_px']} px touched.")
    if honesty and honesty.get("cap_bind_summary"):
        cb = honesty["cap_bind_summary"]; ms = honesty["mono_summary"]
        lines.append(f"Honesty check: mean {cb['mean_frac_dense_pts_cap_bound']*100:.0f}% (max "
                      f"{cb['max_frac_dense_pts_cap_bound']*100:.0f}%) of station points cap-bound "
                      f"(control_rcap=0.7); worst residual uphill step {ms['residual_uphill_max_m_overall']} m "
                      f"in {ms['n_runs_with_residual_uphill']}/{cb['n_runs']} runs; "
                      f"{len(honesty['outside_corridor_components_gt200'])} outside-corridor components flagged "
                      f"(>200 px or |median dz|>25 m).")
    return "\n".join(lines)


def main():
    ctx = C.load_context()
    geom = ctx["geom"]
    zD = np.load(C.OUTD_B / f"{C.SLUG}_lem.npy").astype(np.float32)
    land = ctx["land_district"]
    measure = json.loads((C.WS / "measure_report.json").read_text(encoding="utf-8"))
    design_metrics = json.loads((C.WS / "design_metrics.json").read_text(encoding="utf-8"))
    try:
        all_carve = json.loads((C.WS / "carves" / "all_carve_summary.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        all_carve = {}
    try:
        honesty = json.loads((C.WS / "honesty_checks.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        honesty = {}

    PL.make_base_plate(zD, land, geom, OUT / "PLATE_base_unpainted.png",
                        "Unpainted Stage D baseline (builder_P1/outD_b) of the ET fjord district, for the author "
                        "to sketch corrections on, registered 1:1 (native cells) to every overlay plate below.")

    for lid in ("L1", "L2", "L3"):
        design = json.loads((C.WS / f"control_{lid}_full.json").read_text(encoding="utf-8"))
        carved_path = C.WS / "carves" / f"{lid}_carved.npy"
        carved = np.load(carved_path) if carved_path.exists() else None
        norway_im = NP.make_norway_panel(0.5 * sum(geom.mean_steps()), measure)
        metrics_text = metrics_block(lid, design_metrics, measure["norway"], all_carve.get(lid), honesty.get(lid))
        PL.make_overlay_plate(zD, land, geom, design, f"ET fjord district -- composition {lid}: {design['name']}",
                               CAPTIONS_QUESTION, OUT / f"PLATE_{lid}_overlay_carve.png", carved=carved,
                               norway_panel=norway_im, metrics_text=LAYOUT_BLURB[lid] + "\n\n" + metrics_text)
        PL.make_transparent_overlay(design, geom, land.shape[0], land.shape[1], OUT / f"overlay_{lid}_transparent.png")
        print("wrote plates for", lid)
    print("DONE")


if __name__ == "__main__":
    main()
