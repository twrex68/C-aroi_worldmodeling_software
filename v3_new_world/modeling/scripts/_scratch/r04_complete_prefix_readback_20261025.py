"""Read saved five-step R04 terrain and all tile checkpoints independently."""
# REUSE CHECK: Stage D v54 owns the checkpoint/report format; the pinned R04
# plan readback already reconstructs exact source domain and group ownership.
# P5's saved-file check supplies the comparison contract; no producer is added.
import hashlib
import json
import os
from pathlib import Path

import numpy as np

base = Path(__file__).resolve().parents[4]
rf = base / "v3_new_world/modeling/intermediates/rf1"
old_check = Path(__file__).with_name("r04_complete_plan_readback_20261025.py")
assert hashlib.sha256(old_check.read_bytes()).hexdigest() == "0dc32925c5a2a9f25b54dad5860a07d560f18d0ec2eb86e5874816d0c2dcc75c"
from _scratch import r04_complete_plan_readback_20261025 as prior  # noqa: E402

out = rf / "mountain_lem_20261025_lp_r04_completeprefix_v54"
work = rf / "_work_mountain_lem_20261025_lp_r04_completeprefix_v54"
evidence = base / "ChatGPT/world_model/evidence/LP_R04_20261025"
receipt = evidence / "r04_complete_prefix_readback_v1.json"
assert not receipt.exists()
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
owner = json.loads((evidence / "r04_complete_prefix_owner_v54.result.json").read_text(encoding="utf-8"))
start = json.loads((evidence / "r04_complete_prefix_owner_v54.start.json").read_text(encoding="utf-8"))
assert owner["state"] == "WORKER_EXITED" and owner["exit_code"] == 0
assert owner["accounting"]["active_processes"] == 0
assert start["limits"]["memory_bytes"] == 25769803776 and start["limits"]["wall_seconds"] == 1200
assert start["limits"]["output_bytes"] == 2147483648 and start["limits"]["cpu_count"] == 1
assert owner["logical_output_bytes"] <= 2147483648
report_path = out / "report.json"
report = json.loads(report_path.read_text(encoding="utf-8"))
assert report["producer"] == "l3_mountain_lem_v54.py" and report["window"] == [2560, 2816, 2816, 2048]
assert report["domain_px"] == int(prior.dom.sum()) == 1804054
assert report["tiles"] == len(report["tile_ledger"]) == len(prior.tiles) == 22
assert report["diagnostic_prefix_v53"] == dict(incomplete=True, executed_steps=5,
                                                planned_max_steps=600, acceptance="not_assessed")
assert report["params"]["max_steps"] == 600 and report["all_green"] is False
assert report["steps"]["max"] == 5 and report["steps"]["capped"] == 22
assert not (out / "ACCEPTANCE.json").exists()
names = ("lp_lem.npy", "lp_lem_domain.npy", "lp_lem_start.npy", "lp_lem_raw.npy")
z, domain, zstart, raw = [np.load(out / n, allow_pickle=False) for n in names]
assert all(v.shape == prior.dom.shape for v in (z, domain, zstart, raw))
assert z.dtype == raw.dtype == zstart.dtype == np.float32 and domain.dtype == np.bool_
assert np.array_equal(domain, prior.dom) and np.isfinite(z).all() and np.isfinite(zstart).all() and np.isfinite(raw).all()
assert np.array_equal(raw[~domain], zstart[~domain])
checks = []
for i, (tile, row) in enumerate(zip(prior.tiles, report["tile_ledger"])):
    y0, y1, x0, x1 = tile["bbox"]
    expected = [y0 + 2560, y1 + 2560, x0 + 2816, x1 + 2816]
    assert row["tile"] == i and row["bbox"] == expected and row["steps"] == 5
    planned = row["diagnostic_prefix_v53"]["planned"]
    assert planned in (300, 600)
    assert row["diagnostic_prefix_v53"] == dict(executed=5, planned=planned, incomplete=True)
    assert "|prefix53:5:incomplete" in row["sig"]
    checkpoint = work / f"tile_{i:04d}.npz"
    with np.load(checkpoint, allow_pickle=False) as ck:
        assert set(ck.files) == {"z", "bbox", "meta"}
        assert ck["bbox"].tolist() == [y0, y1, x0, x1]
        assert ck["z"].shape == (y1-y0, x1-x0) and ck["z"].dtype == np.float32
        meta = json.loads(str(ck["meta"]))
        assert meta["sig"] == row["sig"] and meta["steps"] == 5
        assert meta["diagnostic_prefix_v53"] == row["diagnostic_prefix_v53"]
        own = (prior.tog[prior.lab[y0:y1, x0:x1]] == i) & (prior.lab[y0:y1, x0:x1] > 0)
        assert int(own.sum()) == row["own_px"]
        assert np.array_equal(ck["z"][own], raw[y0:y1, x0:x1][own])
        checks.append(dict(tile=i, owned=int(own.sum()), bbox=row["bbox"],
                           checkpoint_sha256=sha(checkpoint), seconds=row["seconds"]))
assert len(list(work.glob("tile_*.npz"))) == 22
with np.load(out / "pass_frame_v19.npz", allow_pickle=False) as frame:
    released, crest = frame["released"], frame["crest"]
assert released.shape == crest.shape == domain.shape
assert np.array_equal(z[crest], zstart[crest]) and not np.any(released & crest)
routes = json.loads((out / "pass_routes_v19.json").read_text(encoding="utf-8"))
assert report["pass_saddles_v19"]["summary"]["shaped"] == 3
assert report["pass_saddles_v19"]["summary"]["proven"] == 3
result = dict(status="diagnostic_only", source_field_sha256=sha(prior.source_dir / "lp_uplift_field.npz"),
              report_sha256=sha(report_path), output_sha256={n: sha(out / n) for n in names},
              owner_seconds=owner["elapsed_seconds"], peak_job_memory_bytes=owner["accounting"]["reported_peak_job_memory_bytes"],
              domain_px=int(domain.sum()), tiles=len(checks), tile_checks=checks,
              raw_held_equal=True, raw_owned_checkpoint_equal=True, crest_final_held_equal=True,
              released_pass_cells=int(released.sum()), held_crest_cells=int(crest.sum()),
              routes_saved=len(routes) if isinstance(routes, list) else len(routes),
              incomplete=True, all_green=False)
with receipt.open("x", encoding="utf-8", newline="\n") as stream:
    json.dump(result, stream, indent=2)
    stream.write("\n"); stream.flush(); os.fsync(stream.fileno())
print(json.dumps({k: result[k] for k in ("status", "report_sha256", "owner_seconds", "peak_job_memory_bytes",
                                          "domain_px", "tiles", "raw_held_equal", "raw_owned_checkpoint_equal",
                                          "crest_final_held_equal", "released_pass_cells", "held_crest_cells", "routes_saved")}))
