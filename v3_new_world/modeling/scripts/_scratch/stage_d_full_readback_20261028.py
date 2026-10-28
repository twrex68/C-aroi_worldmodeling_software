"""Independent saved-file readback of the resumed full-sheet Stage D result.

REUSE CHECK: the verified prefix checker supplies the checkpoint/ownership
contract. This adaptation reads the full-sheet plan, both owners, producer
report, provenance, arrays and every completed tile checkpoint.
"""
import hashlib
import json
import os
from pathlib import Path

import numpy as np
import l3_mountain_lem_v61 as D

root = Path(__file__).resolve().parents[4]
rf = root / "v3_new_world/modeling/intermediates/rf1"
out = rf / "mountain_lem_20261027_candidatefirst_full_v61_lp"
work = rf / "_work_mountain_lem_20261027_candidatefirst_full_v61_lp"
plan_file = rf / "_work_mountain_lem_20261026_lp_full_plan_v61_budget/lp_tile_plan.json"
ev = root / "ChatGPT/world_model/evidence/LP_R04_20261025"
receipt = ev / "lp_candidatefirst_full_v61_readback.json"
assert not receipt.exists()


def sha(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


owner = json.loads((ev / "lp_candidatefirst_full_v61_owner_0002.result.json").read_text(encoding="utf-8"))
start = json.loads((ev / "lp_candidatefirst_full_v61_owner_0002.start.json").read_text(encoding="utf-8"))
first = json.loads((ev / "lp_candidatefirst_full_v61_owner_0001.result.json").read_text(encoding="utf-8"))
recovery = json.loads((ev / "lp_candidatefirst_full_v61_recovery_evidence.json").read_text(encoding="utf-8"))
complete = json.loads((out / "COMPLETE.json").read_text(encoding="utf-8"))
report = json.loads((out / "report.json").read_text(encoding="utf-8"))
provenance = json.loads((out / "PROVENANCE.json").read_text(encoding="utf-8"))
plan = json.loads(plan_file.read_text(encoding="utf-8"))
assert owner["state"] == "WORKER_EXITED" and owner["exit_code"] == 0
assert owner["accounting"]["active_processes"] == 0
assert first["state"] == "WORKER_FAILURE" and first["exit_code"] == 1
assert first["scientific_completion"] is False and owner["scientific_completion"] is False
assert start["limits"]["memory_bytes"] == 34359738368
assert abs(first["elapsed_seconds"] + start["limits"]["wall_seconds"] - 64800) < 1e-6
assert first["elapsed_seconds"] + owner["elapsed_seconds"] < 64800
assert start["limits"]["cpu_count"] == 4 and start["resume_work"] is True
assert owner["logical_output_bytes"] < start["limits"]["output_bytes"]
assert owner["accounting"]["reported_peak_job_memory_bytes"] <= start["limits"]["memory_bytes"]
assert report["producer"] == "l3_mountain_lem_v61.py" and report["slug"] == "lp"
assert report["window"] == [0, 0, 7572, 8192]
assert all(report["gates"][g] is True for g in ("source_minimum_respected", "protection_bit_exact", "held_bit_exact", "ceiling_zero_exceedance", "at_ceiling_share_lt_5pct", "lone_prominence", "lone_no_spike_crater_moat", "outlet_connected"))
assert report["gates"]["one_summit_per_lone"] is False
assert report["gates"]["pass_route_proof"] is False
assert report["all_green"] is False
assert complete["acceptance_state"] == "REVIEW_PENDING" and not (out / "ACCEPTANCE.json").exists()
assert report["tiles"] == len(report["tile_ledger"]) == len(plan["tiles"]) == 153
assert sha(plan_file) == "3e67fef6c7599d7f327833e13f2d8fb9307685aaee3d2793013380ffe9888a80"
assert sha(rf / "uplift_field_20261025_full_native_c34_lp/lp_uplift_field.npz") == "2f2a5c194f56d9bbb623d5d7ae5618571169d3122373140349560725d2c94c98"
assert report["lone_cone_local_ceiling_v55"]["ceiling_excess_cells"] == 0
assert "--lone-ceiling-review-exception" not in start["command"]
assert report["pass_saddles_v19"]["summary"]["shaped"] == 13
assert report["pass_saddles_v19"]["summary"]["proven"] == 12
assert report["lone_summit_violations"] == 46
assert sum(x["reason_v43"] == "height_off_local_target_v56" for x in report["lone_summit_list"]) == 45
assert [(x["lone"], x["reason_v43"]) for x in report["lone_summit_list"] if x["reason_v43"] != "height_off_local_target_v56"] == [(18, "cluster_tie_off_own_target")]
assert [(x["id"], x["ok_route"], x["ok_shape"]) for x in report["pass_saddles_v19"]["complexes"] if x.get("skip") is None and x.get("ok") is False] == [(16, False, True)]

outputs = {}
for row in provenance["outputs"]:
    path = root / row["path"]
    assert path.is_file() and path.stat().st_size == row["bytes"]
    outputs[path.name] = sha(path)
    assert outputs[path.name] == row["sha256"]
assert all(outputs[name] == digest for name, digest in complete["output_hashes"].items() if name in outputs)
names = ("lp_lem.npy", "lp_lem_domain.npy", "lp_lem_start.npy", "lp_lem_raw.npy")
z, domain, zstart, raw = (np.load(out / name, mmap_mode="r", allow_pickle=False) for name in names)
assert all(a.shape == (7572, 8192) for a in (z, domain, zstart, raw))
assert domain.dtype == np.bool_ and all(np.isfinite(a).all() for a in (z, zstart, raw))
assert int(domain.sum()) == report["domain_px"] == sum(t["own_px"] for t in plan["tiles"]) == 11005281
assert np.array_equal(raw[~domain], zstart[~domain])
assert np.array_equal(z[~domain], zstart[~domain])
with np.load(rf / "uplift_field_20261025_full_native_c34_lp/lp_uplift_field.npz", allow_pickle=False) as source:
    protected = source["protect"].copy()
    minimum = source["source_minimum_land_height_m"]
    with np.load(out / "pass_frame_v19.npz", allow_pickle=False) as frame:
        assert set(frame.files) == {"released", "crest"}
        assert not bool((frame["released"] & frame["crest"]).any())
        protected[frame["released"]] = False
        protected[frame["crest"]] = True
    assert np.array_equal(z[protected], zstart[protected])
    finite = np.isfinite(minimum)
    assert bool((z[finite] >= minimum[finite]).all())
lab, tile_of_group, tiles = D.make_tiles(domain, *domain.shape)
assert len(tiles) == 153
checks = []
for i, (tile, row, planned) in enumerate(zip(tiles, report["tile_ledger"], plan["tiles"])):
    bbox = [int(value) for value in tile["bbox"]]
    assert row["tile"] == planned["tile"] == i and row["bbox"] == planned["bbox"] == bbox
    assert 0 < row["steps"] <= 600
    checkpoint = work / f"tile_{i:04d}.npz"
    with np.load(checkpoint, allow_pickle=False) as saved:
        assert set(saved.files) == {"z", "bbox", "meta"}
        assert saved["bbox"].tolist() == bbox
        meta = json.loads(str(saved["meta"]))
        assert meta["sig"] == row["sig"] and meta["steps"] == row["steps"]
        assert meta["tile"] == i and meta["own_px"] == row["own_px"]
        y0, y1, x0, x1 = bbox
        own = (tile_of_group[lab[y0:y1, x0:x1]] == i) & (lab[y0:y1, x0:x1] > 0)
        assert int(own.sum()) == row["own_px"] == planned["own_px"]
        assert np.array_equal(saved["z"][own], raw[y0:y1, x0:x1][own])
        assert bool(np.isfinite(saved["z"]).all())
    checks.append(dict(tile=i, owned=row["own_px"], seconds=row["seconds"],
                       steps=row["steps"],
                       checkpoint_sha256=sha(checkpoint)))
assert len(list(work.glob("tile_*.npz"))) == 153
old = {t["name"]: t["sha256"] for t in recovery["tiles"] if t["name"].endswith(".npz") and not t["name"].endswith("_part.npz")}
assert len(old) == 152
assert all(c["checkpoint_sha256"] == old[f"tile_{c['tile']:04d}.npz"] for c in checks if c["tile"] != 1)
result = dict(schema="stage-d-full-independent-readback-v1", status="g2_stop_pending_author_review", passed=True,
              owner_seconds=owner["elapsed_seconds"], aggregate_owner_seconds=first["elapsed_seconds"] + owner["elapsed_seconds"],
              peak_job_memory_bytes=owner["accounting"]["reported_peak_job_memory_bytes"],
              active_output_bytes=owner["logical_output_bytes"],
              source_field_sha256=sha(rf / "uplift_field_20261025_full_native_c34_lp/lp_uplift_field.npz"),
              report_sha256=sha(out / "report.json"), plan_sha256=sha(plan_file),
              output_sha256=outputs, domain_px=int(domain.sum()), tiles=len(checks), tile_checks=checks,
              ceiling_excess_cells=0, raw_held_equal=True, raw_owned_checkpoint_equal=True,
              prior_tiles_bit_exact=152, failing_pass_complex=16,
              lone_summit_reasons={"height_off_local_target_v56": 45, "cluster_tie_off_own_target": 1},
              terrain_accepted=False, gis_ready=False)
with receipt.open("x", encoding="utf-8", newline="\n") as stream:
    json.dump(result, stream, indent=2)
    stream.write("\n")
    stream.flush()
    os.fsync(stream.fileno())
print(json.dumps({key: result[key] for key in ("status", "passed", "owner_seconds", "peak_job_memory_bytes",
        "active_output_bytes", "domain_px", "tiles", "ceiling_excess_cells", "failing_pass_complex")}))
