"""Carve ALL 30 lake-1-terminating features (11 trunks + 19 branches, the author's 'over two dozen on the northern
lake' set) so the northern-lake zoom plate can show them actually carved to the water, not just a sample."""
import json
import sys
from pathlib import Path

import numpy as np

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
sys.path.insert(0, str(RET / "code"))
import carve_lib as CV

CONTROLS = RET / "controls"
OUT = RET / "carves" / "LP_lake1_demo"
OUT.mkdir(parents=True, exist_ok=True)


def robust_load(path, attempts=8):
    last_err = None
    for _ in range(attempts):
        try:
            with open(path, "r", encoding="utf-8") as fh:
                return json.loads(fh.read())
        except json.JSONDecodeError as e:
            last_err = e
    raise last_err


control = robust_load(CONTROLS / "control_LPF-b1_full.json")
mean_step = 0.5 * (control["mean_step_km"]["dy"] + control["mean_step_km"]["dx"])
acc = json.loads((RET / "code" / "r136_lake_accounting_result.json").read_text(encoding="utf-8"))
ids_wanted = sorted(set(it["id"] for it in acc["lake_term_counts"]["1"]["items"]))
print("features to carve:", len(ids_wanted))

by_id = {f["id"]: f for f in control["features"]}
summary_path = OUT / "carve_summary.json"
summary = json.loads(summary_path.read_text(encoding="utf-8")) if summary_path.exists() else dict(runs=[])
done = {r["feature_id"] for r in summary["runs"] if r.get("ok")}

for i, fid in enumerate(ids_wanted, 1):
    if fid in done:
        continue
    feat = by_id.get(fid)
    if feat is None:
        print(f"  MISSING from control (dropped by a water-fix pass?): {fid}")
        continue
    print(f"[{i}/{len(ids_wanted)}] running {fid} ({feat['kind']}) ...", flush=True)
    meta, _ = CV.run_one(feat, "LP", OUT, mean_step=mean_step)
    meta_small = {k: v for k, v in meta.items() if k != "log_tail"}
    summary["runs"].append(meta_small)
    summary_path.write_text(json.dumps(summary, indent=1), encoding="utf-8")
    print(f"    ok={meta['ok']} elapsed={meta['elapsed_seconds']}s peak={meta['peak_ws_gb']}GB", flush=True)

base = CV.DISTRICT_BASELINE["LP"]
zD = np.load(base["lem_dir"] / f"{base['slug']}_lem.npy").astype(np.float32)
combined = zD.copy()
n_combined = 0
for r in summary["runs"]:
    if not r.get("ok"):
        continue
    gp = OUT / f"out_{r['feature_id']}" / f"{base['slug']}_glacial.npy"
    if gp.exists():
        z = np.load(gp)
        combined = np.minimum(combined, z)
        n_combined += 1
out_path = OUT / "LP_lake1_demo_carved.npy"
np.save(out_path, combined)
print(f"combined {n_combined}/{len(ids_wanted)} successful runs; touched_px={(combined != zD).sum()}")
