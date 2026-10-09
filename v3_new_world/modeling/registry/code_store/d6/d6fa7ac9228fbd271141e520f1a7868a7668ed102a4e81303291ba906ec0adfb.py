"""Agent K (v4): every gate of a scratch post-D run (k51 / k59) in one JSON + a printed table, plus the integrity residuals,
the routing-QA conditioning, the L8 checks, the hill-cap and sea-cliff verdicts.
    python k61_gates.py <run dir> <out json>"""
import json
import sys
from pathlib import Path

R, OUT = Path(sys.argv[1]), Path(sys.argv[2])
S = "farhold_group"
FILES = {
    "districts": f"districts_20261001_v11/{S}_districts.json",
    "seam (driver-style)": f"seam_grade_{S}/report.json",
    "seam grade": f"seam_grade_{S}/seam_grade_report.json",
    "L8": f"l8/l8_routing_20260924_v16_p2d_{S}/{S}_l8_report.json",
    "Stage E v4": f"glacial_{S}/report.json",
    "Stage F v8": f"heights_v17_{S}/{S}_heights_v17.json",
    "spike grade": f"spike_grade_{S}/spike_grade.json",
    "sea-cliff collapse": f"sea_cliff_collapse_{S}/collapse.json",
    "integrity v5": f"drainage_integrity_{S}/integrity.json",
    "routing QA v3": f"routing_qa_{S}/routing_qa.json",
    "hill cap v5": f"hill_cap_check_v5_{S}/hill_cap_check.json",
    "sea-cliff check v2": f"sea_cliff_check_v2_{S}/sea_cliff_check.json",
}
GATE_KEYS = ("gates", "invariants", "checks")
FLAT = ("locked_bitexact", "floors_respected", "cut_cap_respected", "gate_all_ok", "after_check_ok", "only_lowering", "water_bitexact",
        "land_above_water", "changed_within_talus_reach", "changed_only_in_zones", "seeds_all_above_talus", "no_box_cap",
        "null_copy_identical", "only_spike_cells", "water_bit_exact", "no_spike_left_outside_stamps")
out = {}
for name, rel in FILES.items():
    p = R / rel
    if not p.exists():
        out[name] = dict(missing=str(rel))
        continue
    r = json.loads(p.read_text(encoding="utf-8"))
    g = {}
    for k in GATE_KEYS:
        if isinstance(r.get(k), dict):
            g.update(r[k])
    for k in FLAT:
        if k in r:
            g[k] = r[k]
    row = dict(gates=g)
    if name == "integrity v5":
        row["after"] = {k: r["after"][k] for k in ("residual_depressions", "unresolved_km2", "unresolved_share_of_land")}
        row["worst"] = [{k: w[k] for k in ("y", "x", "area_km2", "max_depth_m", "kind")} for w in r["after"]["worst"][:8]]
        row["cut"] = {k: r["cut"].get(k) for k in ("px", "max", "volume_km3")}
        row["fill"] = {k: r["fill"].get(k) for k in ("px", "max", "volume_km3")}
    if name == "routing QA v3":
        row["conditioning"] = r.get("conditioning"); row["agreement"] = r.get("agreement"); row["density"] = r.get("density")
    if name == "hill cap v5":
        row["verdict"] = {k: r.get(k) for k in ("render", "hill_cells", "hill_at_cap_share") if k in r}
    if name == "L8":
        row["land"] = r.get("land"); row["rivers"] = r.get("rivers")
    if name == "seam grade":
        row["change_split"] = r.get("change_split")
    out[name] = row
OUT.write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
for name, row in out.items():
    g = row.get("gates", {})
    bad = [k for k, v in g.items() if v is False]
    print(f"{name:20s}", "MISSING" if "missing" in row else (f"{sum(1 for v in g.values() if v is True)} true, false: {bad}" if g else "(no gate keys)"))
for k in ("after", "worst"):
    print(k, json.dumps(out.get("integrity v5", {}).get(k))[:900])
print("QA conditioning", json.dumps(out.get("routing QA v3", {}).get("conditioning"))[:600])
print("hill cap", json.dumps(out.get("hill cap v5", {}).get("verdict"))[:300])
print("seam change split", json.dumps(out.get("seam grade", {}).get("change_split"))[:500])
