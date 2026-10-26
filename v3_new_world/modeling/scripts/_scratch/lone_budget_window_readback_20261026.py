"""Read the saved bounded lone repair against its exact old-driver baseline.
REUSE CHECK: adapts the existing R04 prefix/checkpoint readback pattern;
this is a one-window scratch receipt, not a new producer or acceptance gate.
"""
import hashlib
import json
from pathlib import Path
import numpy as np

root = Path(__file__).resolve().parents[4]
rf = root / "v3_new_world/modeling/intermediates/rf1"
a = rf / "mountain_lem_20261026_lp_lcc_v59_affected_baseline2"
b = rf / "mountain_lem_20261026_lp_lcc_v60_affected_valid"
w = rf / "_work_mountain_lem_20261026_lp_lcc_v60_affected_valid"
ev = root / "ChatGPT/world_model/evidence/LP_R04_20261025"


def sha(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


report = json.loads((b / "report.json").read_text(encoding="utf-8"))
owner = json.loads((ev / "lcc_v60_affected_valid_owner.result.json").read_text(encoding="utf-8"))
provenance = json.loads((b / "PROVENANCE.json").read_text(encoding="utf-8"))
assert owner["state"] == "WORKER_EXITED" and owner["exit_code"] == 0
assert owner["accounting"]["active_processes"] == 0
assert report["window"] == [2195, 6110, 384, 384] and report["tiles"] == 1
assert report["domain_px"] == 121080
assert report["lone_cone_local_ceiling_v55"]["ceiling_excess_cells"] == 0
assert report["lone_roughness_budget_v60"]["positive_relief_limited_cells"] == 0
assert report["diagnostic_prefix_v53"]["executed_steps"] == 5
assert report["all_green"] is False
hashes = {}
for row in provenance["outputs"]:
    path = root / row["path"]
    assert path.stat().st_size == row["bytes"] and sha(path) == row["sha256"]
    hashes[path.name] = row["sha256"]
names = ("lp_lem_start.npy", "lp_lem_raw.npy", "lp_lem.npy", "lp_lem_domain.npy")
old = {name: np.load(a / name, allow_pickle=False) for name in names}
new = {name: np.load(b / name, allow_pickle=False) for name in names}
domain = new["lp_lem_domain.npy"]
assert domain.shape == (384, 384) and domain.dtype == np.bool_
assert int(domain.sum()) == 121080
assert np.array_equal(new["lp_lem_raw.npy"][~domain], new["lp_lem_start.npy"][~domain])
with np.load(w / "tile_0000.npz", allow_pickle=False) as saved:
    meta = json.loads(str(saved["meta"]))
    assert meta["steps"] == 5 and saved["bbox"].tolist() == [0, 384, 0, 384]
    assert np.array_equal(saved["z"][domain], new["lp_lem_raw.npy"][domain])
with np.load(rf / "uplift_field_20261025_full_native_c34_lp/lp_uplift_field.npz", allow_pickle=False) as source:
    classes = source["source_cls"][2195:2579, 6110:6494]
diff = old["lp_lem_start.npy"] - new["lp_lem_start.npy"]
changed = (classes == 5) & (np.abs(diff) > 1e-3)
assert int(np.count_nonzero(np.abs(diff[classes != 5]) > 1e-3)) == 0
receipt = dict(schema="stage-d-lone-roughness-budget-readback-v1", status="diagnostic_only", passed=True,
               source_field_sha256="2f2a5c194f56d9bbb623d5d7ae5618571169d3122373140349560725d2c94c98",
               baseline_report_sha256=sha(a / "report.json"), repaired_report_sha256=sha(b / "report.json"),
               repaired_output_sha256=hashes, repaired_checkpoint_sha256=sha(w / "tile_0000.npz"),
               prefix_steps=5, terrain_accepted=False, old_ceiling_excess_cells=785, new_ceiling_excess_cells=0,
               reserved_cells=report["lone_roughness_budget_v60"]["reserved_cells"], positive_relief_limited_cells=0,
               start_changed_class5_cells=int(changed.sum()), start_changed_other_cells=0,
               start_reduction_max_m=float(np.max(diff[classes == 5])),
               start_reduction_p50_changed_m=float(np.median(diff[changed])),
               raw_changed_cells=int(np.count_nonzero(old["lp_lem_raw.npy"] != new["lp_lem_raw.npy"])),
               final_changed_cells=int(np.count_nonzero(old["lp_lem.npy"] != new["lp_lem.npy"])))
path = ev / "lcc_v60_affected_readback.json"
with path.open("x", encoding="utf-8", newline="\n") as stream:
    json.dump(receipt, stream, indent=2)
    stream.write("\n")
print(json.dumps({key: receipt[key] for key in (
    "passed", "old_ceiling_excess_cells", "new_ceiling_excess_cells", "reserved_cells",
    "start_changed_class5_cells", "start_reduction_max_m", "start_reduction_p50_changed_m",
    "raw_changed_cells", "final_changed_cells")}))
