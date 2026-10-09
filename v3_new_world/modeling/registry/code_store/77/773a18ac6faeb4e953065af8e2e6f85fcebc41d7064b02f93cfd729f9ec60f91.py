"""agent_D: the full-sheet v24 runs (resumed from a copy of the Q5 tiles) against the tracked v7 generation."""
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
V7 = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1\mountain_lem_20260926_v7_lp")
R7 = json.load(open(V7 / "report.json", encoding="utf-8"))
skip = {"producer", "generation", "date", "tag", "seconds", "tile_ledger", "parallel_v11"}
for nm in ("full_v24off", "full_v24on"):
    run = HERE / "runs" / nm
    if not (run / "report.json").exists():
        print(nm, "missing"); continue
    R = json.load(open(run / "report.json", encoding="utf-8"))
    print("==", nm, "vs mountain_lem_20260926_v7_lp")
    for f in ("lp_lem.npy", "lp_lem_raw.npy", "lp_lem_start.npy", "lp_lem_domain.npy"):
        A = np.load(V7 / f, mmap_mode="r"); B = np.load(run / f, mmap_mode="r")
        eq = bool(np.array_equal(A, B))
        extra = ""
        if not eq:
            d = np.asarray(A) != np.asarray(B)
            ys, xs = np.nonzero(d)
            extra = f"differing {int(d.sum())} cells in rows {ys.min()}-{ys.max()} cols {xs.min()}-{xs.max()}, max |d| {float(np.abs(np.asarray(A, np.float64)[d] - np.asarray(B, np.float64)[d]).max()):.1f}"
        print(f"  {f}: bit-exact={eq} {extra}")
    fa = np.load(V7 / "pass_frame_v19.npz"); fb = np.load(run / "pass_frame_v19.npz")
    print("  pass_frame:", {k: bool(np.array_equal(fa[k], fb[k])) for k in fa.files})
    print("  pass_routes identical:", (V7 / "pass_routes_v19.json").read_text(encoding="utf-8") == (run / "pass_routes_v19.json").read_text(encoding="utf-8"))
    print("  report keys only in one:", sorted(set(R7) ^ set(R)), "| differing:", [k for k in R7 if k in R and k not in skip and json.dumps(R7[k], sort_keys=True) != json.dumps(R[k], sort_keys=True)])
    print("  log:", [ln for ln in (HERE / "runs" / f"{nm}.log").read_text(encoding="utf-8", errors="replace").splitlines() if "tiles to run" in ln], "ledger identical ex. timing:",
          [{k: v for k, v in t.items() if k not in ("seconds", "warm_step", "pid")} for t in R7["tile_ledger"]] == [{k: v for k, v in t.items() if k not in ("seconds", "warm_step", "pid")} for t in R["tile_ledger"]])
    print("  gates:", R["gates"], "all_green", R["all_green"], "seconds", R["seconds"])
    print("  pass summary:", R["pass_saddles_v19"]["summary"])
    if "pass_ramp_v24" in R:
        print("  pass_ramp_v24:", json.dumps(R["pass_ramp_v24"]["complexes"]))
    for c7, c in zip(R7["pass_saddles_v19"]["complexes"], R["pass_saddles_v19"]["complexes"]):
        if c["skip"]:
            continue
        same = json.dumps(c7, sort_keys=True) == json.dumps(c, sort_keys=True)
        if not same:
            rt = c.get("route") or {}
            print(f"  complex {c['id']} CHANGED: ok {c7.get('ok')} -> {c.get('ok')}, max_grade {rt.get('max_grade')}, counter {rt.get('counter_climb_m')}, usable {c.get('usable_crest_share')}, "
                  f"flat {c.get('flat_share')}, bypass {c.get('bypass')}/{c.get('bypass_foot')}, bottleneck {c.get('bottleneck_m')}, col {rt.get('max_m')}, drop {rt.get('drop_to_sides_m')}, km {rt.get('length_km')}")
    print("  other shaped complexes identical:", all(json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True) for a, b in zip(R7["pass_saddles_v19"]["complexes"], R["pass_saddles_v19"]["complexes"]) if not a["skip"] and a["id"] != 14))
    lp7, lp = R7.get("lone_prominence_v19") or {}, R.get("lone_prominence_v19") or {}
    print("  lone checks:", {k: (lp7.get(k), lp.get(k)) for k in ("lones", "prominence_fail", "shape_fail_acted", "shape_fail_untouched")})
    print("  network outlet_connected_frac:", R7["network"].get("outlet_connected_frac"), "->", R["network"].get("outlet_connected_frac"))
