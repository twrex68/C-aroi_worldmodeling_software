"""Independent saved-file readback of the bounded full-sheet Stage D prefix.

REUSE CHECK: R04's saved-prefix checker supplies the checkpoint/ownership
contract. This under-100-line scratch adaptation reads the full-sheet plan,
owner, producer report, provenance, arrays and every tile checkpoint.
"""
import hashlib
import json
import os
from pathlib import Path

import numpy as np
import l3_mountain_lem_v61 as D

root = Path(__file__).resolve().parents[4]
rf = root / "v3_new_world/modeling/intermediates/rf1"
out = rf / "mountain_lem_20261027_lp_candidatefirst_prefix5_v61"
work = rf / "_work_mountain_lem_20261027_lp_candidatefirst_prefix5_v61"
plan_file = rf / "_work_mountain_lem_20261026_lp_full_plan_v61_budget/lp_tile_plan.json"
ev = root / "ChatGPT/world_model/evidence/LP_R04_20261025"
receipt = ev / "lp_candidatefirst_prefix5_v61_readback.json"
assert not receipt.exists()


def sha(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


owner = json.loads((ev / "lp_candidatefirst_prefix5_v61_owner.result.json").read_text(encoding="utf-8"))
start = json.loads((ev / "lp_candidatefirst_prefix5_v61_owner.start.json").read_text(encoding="utf-8"))
report = json.loads((out / "report.json").read_text(encoding="utf-8"))
provenance = json.loads((out / "PROVENANCE.json").read_text(encoding="utf-8"))
plan = json.loads(plan_file.read_text(encoding="utf-8"))
assert owner["state"] == "WORKER_EXITED" and owner["exit_code"] == 0
assert owner["accounting"]["active_processes"] == 0
assert start["limits"]["memory_bytes"] == 34359738368
assert start["limits"]["wall_seconds"] == 1800 and start["limits"]["cpu_count"] == 4
assert owner["logical_output_bytes"] < start["limits"]["output_bytes"]
assert owner["accounting"]["reported_peak_job_memory_bytes"] <= start["limits"]["memory_bytes"]
assert report["producer"] == "l3_mountain_lem_v61.py" and report["slug"] == "lp"
assert report["window"] == [0, 0, 7572, 8192]
assert report["diagnostic_prefix_v53"] == dict(
    incomplete=True, executed_steps=5, planned_max_steps=600, acceptance="not_assessed")
assert all(report["gates"][g] is True for g in ("source_minimum_respected", "protection_bit_exact", "held_bit_exact", "ceiling_zero_exceedance")) and not (out / "ACCEPTANCE.json").exists()
assert report["tiles"] == len(report["tile_ledger"]) == len(plan["tiles"]) == 153
assert sha(plan_file) == "3e67fef6c7599d7f327833e13f2d8fb9307685aaee3d2793013380ffe9888a80"
assert sha(rf / "uplift_field_20261025_full_native_c34_lp/lp_uplift_field.npz") == "2f2a5c194f56d9bbb623d5d7ae5618571169d3122373140349560725d2c94c98"
assert report["lone_cone_local_ceiling_v55"]["ceiling_excess_cells"] == 0
assert "--lone-ceiling-review-exception" not in start["command"]
assert report["pass_saddles_v19"]["summary"]["shaped"] == 13
assert report["pass_saddles_v19"]["summary"]["proven"] == 13

outputs = {}
for row in provenance["outputs"]:
    path = root / row["path"]
    assert path.is_file() and path.stat().st_size == row["bytes"]
    outputs[path.name] = sha(path)
    assert outputs[path.name] == row["sha256"]
names = ("lp_lem.npy", "lp_lem_domain.npy", "lp_lem_start.npy", "lp_lem_raw.npy")
z, domain, zstart, raw = (np.load(out / name, mmap_mode="r", allow_pickle=False) for name in names)
assert all(a.shape == (7572, 8192) for a in (z, domain, zstart, raw))
assert domain.dtype == np.bool_ and all(np.isfinite(a).all() for a in (z, zstart, raw))
assert int(domain.sum()) == report["domain_px"] == sum(t["own_px"] for t in plan["tiles"]) == 11005281
assert np.array_equal(raw[~domain], zstart[~domain])
lab, tile_of_group, tiles = D.make_tiles(domain, *domain.shape)
assert len(tiles) == 153
checks = []
for i, (tile, row, planned) in enumerate(zip(tiles, report["tile_ledger"], plan["tiles"])):
    bbox = [int(value) for value in tile["bbox"]]
    assert row["tile"] == planned["tile"] == i and row["bbox"] == planned["bbox"] == bbox
    assert row["steps"] == 5 and row["diagnostic_prefix_v53"]["incomplete"] is True
    assert row["diagnostic_prefix_v53"]["planned"] in (300, 600)
    checkpoint = work / f"tile_{i:04d}.npz"
    with np.load(checkpoint, allow_pickle=False) as saved:
        assert set(saved.files) == {"z", "bbox", "meta"}
        assert saved["bbox"].tolist() == bbox
        meta = json.loads(str(saved["meta"]))
        assert meta["sig"] == row["sig"] and meta["steps"] == 5
        assert meta["diagnostic_prefix_v53"] == row["diagnostic_prefix_v53"]
        y0, y1, x0, x1 = bbox
        own = (tile_of_group[lab[y0:y1, x0:x1]] == i) & (lab[y0:y1, x0:x1] > 0)
        assert int(own.sum()) == row["own_px"] == planned["own_px"]
        assert np.array_equal(saved["z"][own], raw[y0:y1, x0:x1][own])
    checks.append(dict(tile=i, owned=row["own_px"], seconds=row["seconds"],
                       planned_steps=meta["diagnostic_prefix_v53"]["planned"],
                       checkpoint_sha256=sha(checkpoint)))
assert len(list(work.glob("tile_*.npz"))) == 153
result = dict(schema="stage-d-prefix-independent-readback-v1", status="diagnostic_only", passed=True,
              owner_seconds=owner["elapsed_seconds"], peak_job_memory_bytes=owner["accounting"]["reported_peak_job_memory_bytes"],
              active_output_bytes=owner["logical_output_bytes"],
              source_field_sha256=sha(rf / "uplift_field_20261025_full_native_c34_lp/lp_uplift_field.npz"),
              report_sha256=sha(out / "report.json"), plan_sha256=sha(plan_file),
              output_sha256=outputs, domain_px=int(domain.sum()), tiles=len(checks), tile_checks=checks,
              ceiling_excess_cells=0, raw_held_equal=True,
              raw_owned_checkpoint_equal=True, incomplete=True, terrain_accepted=False, gis_ready=False)
with receipt.open("x", encoding="utf-8", newline="\n") as stream:
    json.dump(result, stream, indent=2)
    stream.write("\n")
    stream.flush()
    os.fsync(stream.fileno())
print(json.dumps({key: result[key] for key in ("status", "passed", "owner_seconds", "peak_job_memory_bytes",
        "active_output_bytes", "domain_px", "tiles", "ceiling_excess_cells", "incomplete")}))
