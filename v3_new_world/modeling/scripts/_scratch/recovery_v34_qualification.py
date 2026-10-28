"""Bounded R149 recovery-path qualification; no owner or terrain launch.

REUSE CHECK: the frozen launch contract and v34 verifier are the test subjects.
No synthetic terrain or new scientific path is introduced.
"""

import copy
import json
import os
from pathlib import Path
import sys
import tempfile

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import c1_s12_medium_chain_v34 as V

project = HERE.parents[2]
base = project / "ChatGPT/world_model/evidence/LP_R04_20261025/lp_candidatefirst_full_v61_owner"
contract_path = base.with_name(base.name + ".contract.json")
frozen = json.loads(contract_path.read_text(encoding="utf-8"))
snapshot = copy.deepcopy(frozen)
old_key = V.PV.rel(HERE / "c1_s12_medium_chain_v33.py")
new_key = V.PV.rel(HERE / "c1_s12_medium_chain_v34.py")
assert snapshot["code"].pop(old_key) == V.PV.sha256(HERE / "c1_s12_medium_chain_v33.py")
snapshot["code"][new_key] = V.PV.sha256(HERE / "c1_s12_medium_chain_v34.py")
command = frozen["command"]
limits = frozen["limits"]
out_dir = (HERE / command[command.index("--out") + 1]).resolve()
work_dir = Path(command[command.index("--work") + 1]).resolve()
report_raw = os.path.relpath(base, HERE)
evidence = os.path.relpath(base.with_name("lp_candidatefirst_full_v61_recovery_evidence.json"), HERE)

def held(evidence_path):
    try:
        V._review_owner_attempt(report_raw, out_dir, work_dir, command, limits,
                                snapshot, evidence_path)
    except SystemExit as exc:
        assert str(exc).startswith("HOLD:"), str(exc)
        return str(exc)
    raise AssertionError("unsafe recovery was admitted")

null_reason = held(None)
print("null hold:", null_reason)
assert "review launch command" in null_reason or "prior review attempt failed" in null_reason
stem, resume, wall = V._review_owner_attempt(
    report_raw, out_dir, work_dir, command, limits, snapshot, evidence)
assert stem.name.endswith("_0002") and resume
assert abs(wall - (64800 - 41614.55944819999)) < 1e-6
with tempfile.NamedTemporaryFile(mode="w", suffix=".json", dir=base.parent,
                                 encoding="utf-8", delete=False) as f:
    bad = Path(f.name)
    obj = json.loads((HERE / evidence).read_text(encoding="utf-8"))
    obj["tiles"][0]["sha256"] = "0" * 64
    json.dump(obj, f)
try:
    assert "checkpoint changed" in held(os.path.relpath(bad, HERE))
finally:
    bad.unlink()
assert not stem.with_name(stem.name + ".start.json").exists()

class OwnerIntercept(Exception):
    pass

def intercept(cmd, *args, **kwargs):
    assert "world_model.owned_process_v3" in cmd
    assert "--resume-work" in cmd
    assert cmd[cmd.index("--wall-seconds") + 1] == str(wall)
    assert cmd[cmd.index("--") + 1:] == command
    raise OwnerIntercept

source_receipt = os.path.relpath(
    base.with_name("lp_full_native_source_verified_v1.json"), HERE)
V.subprocess.run = intercept
sys.argv = ["c1_s12_medium_chain_v34.py", "lp", "20261027_candidatefirst_full_v61",
            "scratch", "--stop-after", "D", "--allow-native-review-stage-d",
            "--verified-native-source", source_receipt,
            "--native-source-evidence", source_receipt,
            "--native-review-workers", "4",
            "--native-job-memory-bytes", "34359738368",
            "--native-job-output-bytes", "25769803776",
            "--native-job-min-free-bytes", "68719476736",
            "--native-job-wall-seconds", "64800",
            "--native-job-cpu-count", "4",
            "--native-job-report", report_raw,
            "--native-review-recovery-evidence", evidence]
try:
    V.main()
except OwnerIntercept:
    pass
else:
    raise AssertionError("runner did not reach exact owner command")
assert not stem.with_name(stem.name + ".start.json").exists()
print(json.dumps({"schema": "stage-d-review-recovery-qualification-v1",
                  "null_path": "held", "valid_recovery": "admitted",
                  "mutated_checkpoint": "held", "owner_command": "exact-intercepted",
                  "attempt": stem.name,
                  "remaining_wall_seconds": wall}, indent=2))
