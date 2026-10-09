"""agent_A v20 copy (2026-09-26: the v20 proof keys -- flat_share is the masked 3x3 test, flat_share_v19 the old one --
and the rim). agent_A (2026-09-26, ADQ-112 / R100-4): the v19 pass frame (the driver's own pass_geometry, imported) on a FULL sheet --
what --pass-saddles would shape and why it skips the rest; and the v18-equivalent proof on the current candidate surface.

    python survey_passes_v19.py <driver.py> <slug> <field> <lem.npy> <out.json>
"""
import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np

SCR = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(SCR))
import cearoi_native_geom_v1 as G  # noqa: E402

RF = SCR.parents[0] / "intermediates" / "rf1"


def main():
    drv, slug, fld, hp, outp = sys.argv[1:6]
    spec = importlib.util.spec_from_file_location("d19", drv)
    D = importlib.util.module_from_spec(spec); spec.loader.exec_module(D)
    part = json.loads((RF / fld / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))["inputs"]["partition"]
    P = np.load(RF / part / f"{slug}_partition.npz"); cls = P["cls"]
    z_rec = np.load(RF / part / f"{slug}_elev_feathered.npy").astype(np.float32)
    F = np.load(RF / fld / f"{slug}_uplift_field.npz")
    nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
    t0 = time.perf_counter()
    rows = D.pass_geometry(cls, F["protect"], F["pass_col"], z_rec, F["z_start"].astype(np.float32), nt, 0, 0)
    tg = time.perf_counter() - t0
    z = np.load(hp)
    out = []
    for r in rows:
        e = {k: r[k] for k in ("id", "px", "bbox", "classes", "skip", "mode", "pocket_px", "enclosed_not_absorbed_px", "approach_groups")}
        if not r["skip"]:
            e.update({k: r[k] for k in ("crest_px", "crest_extent_km", "L_app_km", "zone_px", "crest_in_pocket_px")})
            e["spur_px"] = int(r["spur"].sum()); e["control_m"] = round(r["ctrl_med"], 1); e["tol_m"] = round(r["tol"], 1)
            pr, _ = D.pass_route_proof(z, r)
            e["candidate_surface_proof"] = {k: pr.get(k) for k in ("ok", "ok_route", "ok_usable", "ok_shape", "flat_share", "flat_share_v19", "flat_share_v19_original_polygon", "rim_px",
                                                                    "bottleneck_m", "bottleneck_foot_m", "bypass_foot", "usable_crest_share")}
        out.append(e)
    sh = [e for e in out if not e["skip"]]
    summ = dict(slug=slug, heights=str(hp), geometry_seconds=round(tg, 1), complexes=len(out), shaped=len(sh), shaped_px=sum(e["px"] for e in sh),
                skipped={k: sum(1 for e in out if e["skip"] == k) for k in sorted({str(e["skip"]) for e in out if e["skip"]})},
                skipped_px={k: sum(e["px"] for e in out if e["skip"] == k) for k in sorted({str(e["skip"]) for e in out if e["skip"]})},
                one_sided=sum(1 for e in sh if e["mode"] == "one_sided"), pockets_absorbed_px=sum(e["pocket_px"] for e in sh),
                spur_px=sum(e["spur_px"] for e in sh),
                candidate_flat_share_p50=round(float(np.median([e["candidate_surface_proof"]["flat_share"] for e in sh])), 3) if sh else None,
                candidate_proof_ok=sum(1 for e in sh if e["candidate_surface_proof"]["ok"]),
                candidate_foot_bypass=sum(1 for e in sh if e["candidate_surface_proof"]["bypass_foot"]))
    Path(outp).write_text(json.dumps(dict(summary=summ, complexes=out), indent=1), encoding="utf-8")
    print(json.dumps(summ, indent=1))


main()
