"""l07: the per-sheet tables (markdown) from a run's collapse.json files, and the bit-exact comparison of two runs.
usage: python l07_table.py <run> [<run2 for the bit-exact check>]"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

S = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\4a6a0a52-4611-489e-a654-373dc27d01b9\scratchpad\agent_L")
SLUGS = ["ela_tarem", "lp", "kethara", "arisca_ulthwain", "karas_guran", "kal_torith", "alturasia", "kal_ushar", "maris", "sironia", "polnaria"]
run = sys.argv[1]
run2 = sys.argv[2] if len(sys.argv) > 2 else None


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def f3(v):
    return "—" if v is None else "/".join(f"{x:,.0f}" for x in v)


def fk(v):
    return "—" if v is None else "/".join(f"{x:.2f}" for x in v)


L = []
L.append("| sheet | before: sea / fjord / lake / channel over 1,100 m (max drop) | seeds | zones | lowered cells | km² | km³ | lowering p50/p90/max m | run p50/max km | reach p50/max km | gates | s |")
L.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
G = []
K = []
X = []
for slug in SLUGS:
    d = S / "runs" / run / f"collapse_{slug}"
    r = json.loads((d / "collapse.json").read_text(encoding="utf-8"))
    b = r["before_check"]
    before = " / ".join(str(b[k]["over_limit"]) for k in ("sea", "fjord", "lake", "channel"))
    mx = max([b[k]["drop_max_m"] or 0 for k in b])
    lw = r["lowered"]
    seeds = sum(v["seeds"] for v in r["per_kind"].values())
    gates = r["gates"]
    gk = [k for k in ("after_check_ok", "only_lowering", "water_bitexact", "land_above_water", "changed_within_talus_reach",
                      "changed_only_in_zones", "seeds_all_above_talus", "no_box_cap")]
    ok = all(gates[k] for k in gk) and (gates["null_copy_identical"] in (None, True))
    allrun = None
    pk_all = [v for v in r["per_kind"].values() if v["cells_lowered"]]
    run_s = fk(None)
    if lw["cells"]:
        import numpy as _np
        C = np.load(d / f"{slug}_collapse_cells.npz")
        low = C["z_new"] < C["z_old"]
        run_s = fk([float(np.median(C["run_km"][low])), float(C["run_km"][low].max())])
        reach_s = fk([float(np.median(C["reach_km"][low])), float(C["reach_km"][low].max())])
    else:
        reach_s = "—"
    L.append(f"| {slug} | {before} ({mx:,.0f}) | {seeds:,} | {r['collapse_zones']} | {lw['cells']:,} | {lw['km2']:,.0f} | {lw['volume_km3']:,.0f} | "
             f"{f3(lw['lowering_p50_p90_max_m'])} | {run_s} | {reach_s} | {'all green' if ok else 'RED ' + str({k: gates[k] for k in gk if not gates[k]})}"
             f"{' (byte-identical copy)' if gates['null_copy_identical'] else ''} | {r['seconds']} |")
    for k, v in r["per_kind"].items():
        if v["cells_lowered"]:
            K.append(f"| {slug} | {k} | {v['seeds']:,} | {v['cells_lowered']:,} | {v['km2_lowered']:,.1f} | {f3(v['lowering_p50_p90_max_m'])} | "
                     f"{fk(v['talus_run_p50_max_km'])} | {fk(v['reach_to_water_p50_max_km'])} | {v['volume_km3']:,.1f} |")
    lones = r["lones"]
    lrows = "; ".join(f"lone {q['lone']} ({q['px']} px) {q['top_old_m']:,.0f}→{q['top_new_m']:,.0f}" for q in lones["rows"] if q["summit_lowered"])
    pas = r["passes"]
    cors = ", ".join(f"{c}: {v['cells']} cells ≤ {v['lowering_max_m']:.0f} m" for c, v in pas["corridors"].items())
    X.append(f"| {slug} | {lones['stamps_touched']} | {lones['summits_lowered']} {('(' + lrows + ')') if lrows else ''} | {r['range_cells']['cells_lowered']:,} "
             f"({f3(r['range_cells']['lowering_p50_max_m'])}) | {pas['cells_lowered']} {('[' + cors + ']') if cors else ''}; pass_col {pas.get('field_pass_col_cells_lowered', '—')} | "
             f"{r['floor_held_cells']} | {r['zone_cells_cliff_top_level_differs_from_nearest_water']} | "
             f"{fk(r['talus_slope_deg_between_lowered_neighbours']['p50_p99_max'])} | {r['not_collapsed_above_talus']['cells']:,} ({r['not_collapsed_above_talus']['km2']:,.0f} km², excess p50/max {f3(r['not_collapsed_above_talus']['excess_p50_max_m'])}) | "
             f"{r['depressions']['new_depressions']} ({r['depressions']['new_cells']} cells, ≤ {r['depressions']['new_max_depth_m']} m); removed {r['depressions']['removed_depressions']}; deeper {r['depressions']['deeper_existing']} | "
             f"{r['by' if False else 'lowered']['by_class']} |")
    if run2:
        d2 = S / "runs" / run2 / f"collapse_{slug}"
        a1, a2 = sha(d / f"{slug}_elev_collapsed.npy"), sha(d2 / f"{slug}_elev_collapsed.npy")
        C1, C2 = np.load(d / f"{slug}_collapse_cells.npz"), np.load(d2 / f"{slug}_collapse_cells.npz")
        same_cells = all(np.array_equal(C1[k], C2[k]) for k in C1.files)
        j1 = json.loads((d / "collapse.json").read_text(encoding="utf-8"))
        j2 = json.loads((d2 / "collapse.json").read_text(encoding="utf-8"))
        for j in (j1, j2):
            j.pop("seconds", None); j.pop("log", None)
            j["outputs"].pop("x", None)
        same_json = json.dumps(j1, sort_keys=True).replace(run, "R").replace(run2, "R") == json.dumps(j2, sort_keys=True).replace(run2, "R").replace(run, "R")
        G.append(f"| {slug} | {a1[:16]}… | {'identical' if a1 == a2 else 'DIFFERENT'} | {'identical' if same_cells else 'DIFFERENT'} | {'identical' if same_json else 'DIFFERENT'} |")
print("\n".join(L))
print()
print("| sheet | kind (the cliff top's water) | seeds | cells lowered | km² | lowering p50/p90/max m | run p50/max km | reach p50/max km | km³ |")
print("|---|---|---|---|---|---|---|---|---|")
print("\n".join(K))
print()
print("| sheet | lone stamps touched | lone summits lowered (old→new top) | range cells lowered (p50/max m) | pass cells lowered [corridor] ; field pass_col | floor-held | cliff-top level ≠ nearest water | slope between lowered neighbours p50/p99/max ° | above the talus, not collapsed | new closed depressions | lowered cells by class |")
print("|---|---|---|---|---|---|---|---|---|---|---|")
print("\n".join(X))
if G:
    print()
    print(f"| sheet | elev sha256 ({run}) | elev {run} vs {run2} | cells npz arrays | collapse.json (less seconds / log) |")
    print("|---|---|---|---|---|")
    print("\n".join(G))
