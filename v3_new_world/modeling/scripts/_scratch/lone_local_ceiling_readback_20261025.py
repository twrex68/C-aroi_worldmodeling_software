"""Independent saved-file readback for the four focused Stage D LP diagnostics."""
# REUSE CHECK: Stage D v56 owns the report/checkpoint contract; the R04 prefix
# readback and source receipt supply the comparison pattern. This is a scratch
# diagnostic, not a second producer or a terrain-acceptance checker.
import hashlib
import json
import os
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

base = Path(__file__).resolve().parents[4]
rf = base / "v3_new_world/modeling/intermediates/rf1"
ev = base / "ChatGPT/world_model/evidence/LP_R04_20261025"
names = ("parent_v54", "null_v55", "local_v55", "gate_v56")
generations = tuple("mountain_lem_20261025_lp_lcc_focus_" + name for name in names)
source = rf / "uplift_field_20261025_full_native_c34_lp/lp_uplift_field.npz"
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
assert sha(source) == "2f2a5c194f56d9bbb623d5d7ae5618571169d3122373140349560725d2c94c98"
with np.load(source, allow_pickle=False) as f:
    sw = (slice(3008, 3200), slice(4152, 4344))
    cls, ceil, protect = f["source_cls"][sw], f["ceiling"][sw], f["protect"][sw]
    target, source_start = f["lone_target"][sw], f["z_start"][sw]
lab, n = ndimage.label(cls == 5, np.ones((3, 3), bool))
assert n == 1 and int((cls == 5).sum()) == 4946
assert not np.any(lab[[0, -1], :]) and not np.any(lab[:, [0, -1]])
lone = (cls == 5) & ~protect
assert not np.any(source_start[lone] > ceil[lone] + 0.001)

rows, arrays, checkpoints, reports = [], [], [], []
members = ("lp_lem.npy", "lp_lem_domain.npy", "lp_lem_start.npy", "lp_lem_raw.npy")
for label, generation in zip(names, generations):
    out, work = rf / generation, rf / ("_work_" + generation)
    stem = ev / ("lcc_focus_" + label)
    owner = json.loads((stem.with_suffix(".result.json")).read_text(encoding="utf-8"))
    launch = json.loads((stem.with_suffix(".start.json")).read_text(encoding="utf-8"))
    report = json.loads((out / "report.json").read_text(encoding="utf-8"))
    assert owner["state"] == "WORKER_EXITED" and owner["exit_code"] == 0
    assert owner["accounting"]["active_processes"] == 0
    assert launch["limits"]["memory_bytes"] == 25769803776 and launch["limits"]["wall_seconds"] == 600
    assert launch["limits"]["output_bytes"] == 2147483648 and launch["limits"]["cpu_count"] == 1
    assert report["window"] == [3008, 4152, 192, 192] and report["tiles"] == 1
    assert report["diagnostic_prefix_v53"] == dict(incomplete=True, executed_steps=5,
                                                   planned_max_steps=600, acceptance="not_assessed")
    assert report["tile_ledger"][0]["steps"] == 5 and report["all_green"] is False
    assert not (out / "ACCEPTANCE.json").exists()
    a = [np.load(out / member, allow_pickle=False) for member in members]
    z, domain, start, raw = a
    assert all(v.shape == (192, 192) for v in a)
    assert z.dtype == start.dtype == raw.dtype == np.float32 and domain.dtype == np.bool_
    assert np.isfinite(z).all() and np.isfinite(start).all() and np.isfinite(raw).all()
    assert int(domain.sum()) == report["domain_px"] == report["tile_ledger"][0]["own_px"] == 17703
    assert np.array_equal(raw[~domain], start[~domain]) and np.array_equal(z[protect], start[protect])
    with np.load(work / "tile_0000.npz", allow_pickle=False) as checkpoint:
        assert checkpoint["bbox"].tolist() == [0, 192, 0, 192]
        assert np.array_equal(checkpoint["z"][domain], raw[domain])
        meta = json.loads(str(checkpoint["meta"]))
        assert meta["steps"] == 5 and meta["sig"] == report["tile_ledger"][0]["sig"]
        checkpoints.append({key: checkpoint[key].copy() for key in ("z", "bbox")})
        checkpoints[-1]["sig"] = meta["sig"]
    assert json.loads((out / "pass_routes_v19.json").read_text(encoding="utf-8")) == []
    rows.append(dict(label=label, wall_seconds=owner["elapsed_seconds"],
                     peak_memory_bytes=owner["accounting"]["reported_peak_job_memory_bytes"],
                     output_bytes=owner["logical_output_bytes"], report_sha256=sha(out / "report.json"),
                     array_sha256={member: sha(out / member) for member in members},
                     lone_summit_violations=report["lone_summit_violations"],
                     shape_fail_untouched=report["lone_prominence_v19"]["shape_fail_untouched"]))
    arrays.append(a)
    reports.append(report)

for pair in ((0, 1), (2, 3)):
    i, j = pair
    assert all(np.array_equal(x, y) for x, y in zip(arrays[i], arrays[j]))
    assert np.array_equal(checkpoints[i]["z"], checkpoints[j]["z"])
    assert np.array_equal(checkpoints[i]["bbox"], checkpoints[j]["bbox"])
    assert checkpoints[i]["sig"] == checkpoints[j]["sig"]
assert reports[0]["gates"] == reports[1]["gates"]
assert {k for k in reports[2]["gates"] if reports[2]["gates"][k] != reports[3]["gates"][k]} == {"one_summit_per_lone"}
assert reports[2]["lone_summit_violations"] == 1 and reports[3]["lone_summit_violations"] == 0
assert reports[3]["gates"]["one_summit_per_lone"] is True
assert reports[2]["lone_cone_local_ceiling_v55"] == reports[3]["lone_cone_local_ceiling_v55"]
assert reports[3]["lone_cone_local_ceiling_v55"]["ceiling_excess_cells"] == 0
assert reports[3]["lone_cone_local_ceiling_v55"]["changed_start_cells"] == 1266
assert not np.any(arrays[3][2][lone] > ceil[lone] + 0.001)
changed_start = arrays[0][2] != arrays[2][2]
assert int(changed_start.sum()) == 1266 and not np.any(changed_start & ~lone)
changed_raw = int(np.sum(arrays[0][3] != arrays[2][3]))
changed_final = int(np.sum(arrays[0][0] != arrays[2][0]))
sys.path.insert(0, str(base / "v3_new_world/modeling/scripts"))
from l3_mountain_lem_v56 import _lone_local_height_gate_v56
site = np.unravel_index(np.argmax(arrays[3][0] * lone), lone.shape)
top, local_target = float(arrays[3][0][site]), float(target[site])
assert _lone_local_height_gate_v56(top, local_target)[0]
assert not _lone_local_height_gate_v56(top - 5.0, local_target)[0]
assert _lone_local_height_gate_v56(2500, 2500)[0] and not _lone_local_height_gate_v56(2497, 2500)[0]
assert _lone_local_height_gate_v56(2600, 2500, 2600)[0]
result = dict(status="diagnostic_only", source_sha256=sha(source), crop=[3008, 4152, 192, 192],
              complete_lone_cells=int(lone.sum()), runs=rows, null_array_and_checkpoint_equal=True,
              gate_only_array_and_checkpoint_equal=True, local_start_ceiling_excess=0,
              start_changed=1266, raw_changed=changed_raw, final_changed=changed_final,
              local_gate_controls_pass=True, all_runs_incomplete=True)
receipt = ev / "lcc_focus_four_run_readback_v1.json"
with receipt.open("x", encoding="utf-8", newline="\n") as stream:
    json.dump(result, stream, indent=2)
    stream.write("\n"); stream.flush(); os.fsync(stream.fileno())
print(json.dumps({k: result[k] for k in ("status", "start_changed", "raw_changed", "final_changed",
                                          "local_start_ceiling_excess", "null_array_and_checkpoint_equal",
                                          "gate_only_array_and_checkpoint_equal", "local_gate_controls_pass")}))
