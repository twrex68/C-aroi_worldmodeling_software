"""agent_A (2026-09-26, ADQ-113 / R100-5: "every lone is checked"): the v19 lone checks (the driver's own lone_checks,
imported) on EVERY lone of a full-sheet Stage D output -- the baseline of the current candidates, before any v19 run.

    python survey_lones_v19.py <driver.py> <slug> <field> <lem.npy> <out.json>

Reports per lone: summit, local base (ring median), ring p90 (range cells aside), prominence, P_min, spike / crater /
moat, record relief, and whether it fails the proposed gate (prominence < P_min or summit < ring p90); the failures are
the lones --lone-prominence would act on (their want = the new target it would aim for, before the tier cap).
"""
import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy import ndimage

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
    z_rec = np.load(RF / part / f"{slug}_elev_feathered.npy", mmap_mode="r")
    z = np.load(hp, mmap_mode="r")
    F = np.load(RF / fld / f"{slug}_uplift_field.npz"); upl = F["upl_type"]
    nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
    step = float(np.mean(nt.mean_step_km()))
    rpx = max(2, int(round(D.LONE_RING_KM / step)))
    lab, n = ndimage.label(cls == 5, np.ones((3, 3), bool))
    t0 = time.perf_counter()
    rows = []
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        if sl is None:
            continue
        la = float(np.asarray(nt.latlon((sl[0].start + sl[0].stop) / 2.0, (sl[1].start + sl[1].stop) / 2.0)[0]))
        dyk, dxk = (float(v) for v in nt.step_km(la))
        c = D.lone_checks(z, z_rec, cls, lab, i, sl, rpx, dyk, dxk)
        c["on_upland"] = bool(ndimage.binary_dilation(lab[sl] == i, np.ones((3, 3), bool), 3)[upl[sl] > 0].any())
        c["tier_cap"] = D.lone_cap(c["record_top"], c["top"])
        rows.append(c)
    fail = [c for c in rows if not c["prom_ok"]]
    summ = dict(slug=slug, heights=str(hp), lones=len(rows), ring_px=rpx, seconds=round(time.perf_counter() - t0, 1),
                gate="prominence >= P_min = min(200 m, 0.15 x r_eq) and summit >= ring p90 (range cells aside)",
                fail=len(fail), fail_negative_prominence=sum(1 for c in fail if c["prominence"] < 0),
                fail_below_p90_only=sum(1 for c in fail if c["prominence"] >= c["p_min"] - 0.5),
                fail_on_upland=sum(1 for c in fail if c["on_upland"]),
                fail_px_hist={"1-4": sum(1 for c in fail if c["px"] < 5), "5-19": sum(1 for c in fail if 5 <= c["px"] < 20), ">=20": sum(1 for c in fail if c["px"] >= 20)},
                want_over_tier_cap=sum(1 for c in fail if c["want"] > c["tier_cap"]),
                shape_fail_all=sum(1 for c in rows if not c["shape_ok"]),
                failing=sorted(fail, key=lambda c: c["prominence"]))
    Path(outp).write_text(json.dumps(dict(summary=summ, rows=rows), indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in summ.items() if k != "failing"}, indent=1))
    for c in summ["failing"]:
        print({k: c[k] for k in ("lone", "y", "x", "px", "top", "base", "ring_p90", "prominence", "p_min", "record_relief", "want", "tier_cap", "on_upland")})


main()
