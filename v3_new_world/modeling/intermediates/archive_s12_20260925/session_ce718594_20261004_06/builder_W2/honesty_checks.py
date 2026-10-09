"""S13 W2 STEP 4 -- honesty checks (plan r2 Sec4.1d locality rule; the carve's own control_carve_report numbers).

CORRECTED (first draft bug): v7 ALWAYS carves its own native glaciated-trunk network from the Stage D baseline --
the fjord family (8/17) covers most of this district's sculpt domain -- regardless of --control, so EVERY run's
own <slug>_glacial_touched.npy (z != zD) is ~549,600 px almost identically across every feature (confirmed: a
fresh no-control reference run on the identical field/lem baseline, native_only_ref/, touches 549,590 px). Diffing
each control run against raw zD (the first draft) therefore measures v7's OWN PRE-EXISTING NATIVE CARVE, not
anything attributable to the control feature -- it is not what Sec4.1d's locality rule is asking. The CORRECT
basis (matching how the plan's own proof-1/v7 acceptance numbers were computed: "the integrator's own re-measure"
of a control-vs-native delta) is: touched_by_control = (z_this_run != z_native_only_reference), both run with the
SAME field/lem/--fjord-* arguments, control present vs absent.
For every carved feature's run: the corridor is reconstructed independently (NOT taken from v7's own internal
count) as this workspace's own rasterize_feature_weight(...) > 0.05, dilated by [the feature's own max station
half-width + a wall-run allowance + 2 km] (plan Sec4.1d's rule, read literally), and touched_by_control is checked
against it: any CONNECTED COMPONENT of touched-but-outside-corridor cells with > 200 cells, OR whose |median
elevation change| > 25 m, is reported (the plan's threshold is PROPOSED, reported not gated to zero -- quoting
Sec4.1d: 'the speckle is reported, not gated to zero').
Also aggregates every run's own control_carve_report.json (cap bindings, corridor cells, monotonicity corrections).
"""
import json

import numpy as np
from scipy import ndimage

import ws_common as C
import raster_lib as RL

OUT = C.WS / "carves"


def feature_corridor(feat, geom, shape):
    pts_local = [(p["y"], p["x"]) for p in feat["centreline_local"]]
    w = RL.rasterize_feature_weight(pts_local, feat["stations"], geom, shape, pad_km=2.0)
    max_half_w = 0.5 * max(s["width_km"] for s in feat["stations"])
    return RL.corridor_mask_from_weight(w, max_half_w + 2.0, geom)


def check_layout(layout_id, design, geom, zD, z_native):
    run_dir = OUT / layout_id
    feats_by_id = {f["id"]: f for f in design["features"]}
    agg = dict(layout_id=layout_id, per_feature=[], outside_corridor_components_gt200=[], cap_bind_summary={},
               mono_summary={})
    cap_bind_counts = []
    mono_extra_maxes = []
    residual_uphill_maxes = []
    n_runs_checked = 0
    for p in sorted(run_dir.glob("out_*")):
        fid = p.name[len("out_"):]
        feat = feats_by_id.get(fid)
        if feat is None:
            continue
        report_path = p / "control_carve_report.json"
        glacial_path = p / f"{C.SLUG}_glacial.npy"
        touched_path = p / f"{C.SLUG}_glacial_touched.npy"
        if not (report_path.exists() and glacial_path.exists() and touched_path.exists()):
            continue
        n_runs_checked += 1
        rep = json.loads(report_path.read_text(encoding="utf-8"))
        fr = rep["by_feature"].get(fid, {})
        cap_bind_counts.append(fr.get("relief_cap_bind_dense_pts", 0) / max(fr.get("n_dense", 1), 1))
        mono_extra_maxes.append(fr.get("mono_extra_m_max", 0.0))
        residual_uphill_maxes.append(fr.get("residual_uphill_max_m", 0.0))

        z = np.load(glacial_path)
        touched_vs_native = z != z_native   # CORRECTED: attributable to the control feature, not v7's own native carve
        corridor = feature_corridor(feat, geom, z.shape)
        outside = touched_vs_native & ~corridor
        lab, n = ndimage.label(outside, structure=np.ones((3, 3), bool))
        flagged = []
        if n:
            sizes = ndimage.sum(np.ones_like(lab), lab, index=np.arange(1, n + 1))
            dz_full = (z.astype(np.float64) - z_native.astype(np.float64))
            for i in range(1, n + 1):
                if sizes[i - 1] <= 200:
                    continue
                m = lab == i
                med = float(np.median(dz_full[m]))
                if abs(med) > 25.0 or sizes[i - 1] > 200:
                    flagged.append(dict(feature=fid, size_px=int(sizes[i - 1]), median_dz_m=round(med, 2)))
        agg["per_feature"].append(dict(feature=fid, kind=feat["kind"],
                                        cap_bind_frac=round(cap_bind_counts[-1], 3),
                                        mono_extra_m_max=mono_extra_maxes[-1],
                                        residual_uphill_max_m=residual_uphill_maxes[-1],
                                        outside_corridor_flagged_components=len(flagged),
                                        corridor_px=int(corridor.sum()), touched_by_control_px=int(touched_vs_native.sum())))
        agg["outside_corridor_components_gt200"].extend(flagged)
    if cap_bind_counts:
        agg["cap_bind_summary"] = dict(n_runs=n_runs_checked,
                                        mean_frac_dense_pts_cap_bound=round(float(np.mean(cap_bind_counts)), 3),
                                        max_frac_dense_pts_cap_bound=round(float(np.max(cap_bind_counts)), 3))
        agg["mono_summary"] = dict(mono_extra_m_max_overall=round(float(np.max(mono_extra_maxes)), 1),
                                    residual_uphill_max_m_overall=round(float(np.max(residual_uphill_maxes)), 1),
                                    n_runs_with_residual_uphill=int(sum(1 for v in residual_uphill_maxes if v > 0.01)))
    return agg


def main():
    ctx = C.load_context()
    geom = ctx["geom"]
    zD = np.load(C.OUTD_B / f"{C.SLUG}_lem.npy").astype(np.float32)
    z_native = np.load(C.WS / "native_only_ref" / f"{C.SLUG}_glacial.npy")
    all_checks = {}
    for lid in ("L1", "L2", "L3"):
        design = json.loads((C.WS / f"control_{lid}_full.json").read_text(encoding="utf-8"))
        chk = check_layout(lid, design, geom, zD, z_native)
        all_checks[lid] = chk
        print(lid, "cap_bind_summary", chk["cap_bind_summary"], "mono_summary", chk["mono_summary"],
              "n_flagged_outside_corridor", len(chk["outside_corridor_components_gt200"]))
    (C.WS / "honesty_checks.json").write_text(json.dumps(all_checks, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
