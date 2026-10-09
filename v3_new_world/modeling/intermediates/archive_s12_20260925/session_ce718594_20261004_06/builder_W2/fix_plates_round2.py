"""S13 W2 -- plate-fix round (coordinator feedback, 2026-10-04): the carve data was real but the first-round
plates hid it (AFTER overview indistinguishable from BEFORE at display scale; zoom panels centered on a
dens-filter pick that wasn't re-validated against the correct native-only baseline). Regenerates ONLY the four
overlay/carve PNGs (PLATE_L1/L2/L3_overlay_carve.png) and the three transparent overlays (stroke width changed,
trivial); PLATE_base_unpainted.png is left untouched (not re-run from here).

Fixes, each cited to the coordinator's own numbers where given:
1. ZOOM panels: centered on each layout's own largest-area connected component of (native_only_ref - carved) > 1 m
   (plate_lib.largest_deepened_clusters), not a dens-filter pick against the wrong baseline. BEFORE-zoom now
   renders native_only_ref (the fair "no composition" baseline); AFTER-zoom renders the carved surface, both at
   native-cell fidelity, same tint/light. A second zoom pair is added per layout (the next-largest component at
   least 150 px from the first) and inspected below for a junction/hanging-tributary view.
2. AFTER overview: translucent blue "composition carve depth" wash where native_only_ref - carved > 1 m, alpha
   linear in depth saturating at 400 m (plate_lib.depth_tint), legend entry added.
3. BEFORE overview: trunk stroke width 3->6, tributary 2->3 px (plate_lib.TRUNK_W_OVERVIEW/TRIB_W_OVERVIEW).
4. Caption: per-layout deepened-px count and max depth (vs native_only_ref) appended to the existing caveat text.
"""
import json

import numpy as np

import ws_common as C
import plate_lib as PL
import norway_panel as NP
import make_final_plates as MFP   # reuse its metrics_block/LAYOUT_BLURB/CAPTIONS_QUESTION unchanged

OUT = C.WS


def main():
    ctx = C.load_context()
    geom = ctx["geom"]
    zD = np.load(C.OUTD_B / f"{C.SLUG}_lem.npy").astype(np.float32)
    land = ctx["land_district"]
    z_native = np.load(C.WS / "native_only_ref" / f"{C.SLUG}_glacial.npy")
    measure = json.loads((C.WS / "measure_report.json").read_text(encoding="utf-8"))
    design_metrics = json.loads((C.WS / "design_metrics.json").read_text(encoding="utf-8"))
    all_carve = json.loads((C.WS / "carves" / "all_carve_summary.json").read_text(encoding="utf-8"))
    honesty = json.loads((C.WS / "honesty_checks.json").read_text(encoding="utf-8"))

    report = {}
    for lid in ("L1", "L2", "L3"):
        design = json.loads((C.WS / f"control_{lid}_full.json").read_text(encoding="utf-8"))
        carved = np.load(C.WS / "carves" / f"{lid}_carved.npy")
        zoom_centers = PL.largest_deepened_clusters(z_native, carved, min_depth_m=1.0, n=2, min_sep_px=150)
        norway_im = NP.make_norway_panel(0.5 * sum(geom.mean_steps()), measure)
        metrics_text = MFP.metrics_block(lid, design_metrics, measure["norway"], all_carve.get(lid), honesty.get(lid))
        out_path = OUT / f"PLATE_{lid}_overlay_carve.png"
        PL.make_overlay_plate(zD, land, geom, design, f"ET fjord district -- composition {lid}: {design['name']}",
                               MFP.CAPTIONS_QUESTION, out_path, carved=carved, norway_panel=norway_im,
                               metrics_text=MFP.LAYOUT_BLURB[lid] + "\n\n" + metrics_text,
                               z_native=z_native, zoom_centers=zoom_centers)
        PL.make_transparent_overlay(design, geom, land.shape[0], land.shape[1], OUT / f"overlay_{lid}_transparent.png")
        report[lid] = dict(zoom_centers=zoom_centers,
                            sha256=C.sha256_file(out_path))
        print(lid, "zoom_centers", zoom_centers, "sha256", report[lid]["sha256"][:16])
    (OUT / "plate_fix_round2_report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    print("DONE")


if __name__ == "__main__":
    main()
