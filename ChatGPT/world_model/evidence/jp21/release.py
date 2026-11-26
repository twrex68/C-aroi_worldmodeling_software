"""Post D-58 to the existing ledger without crediting new storage."""
import hashlib
import json
import os
from pathlib import Path

D = Path(__file__).resolve().parent
path = D.parent / "LP_R04_20261025/repair25_approved_cycle_20261101.json"
approval = json.loads((D / "APPROVAL.json").read_text(encoding="utf8"))
assert approval["execution_authorized"] and approval["attempts"] == approval["layouts"] == 1
assert hashlib.sha256((D.parent/"rc21/APPROVAL_SCOPE.json").read_bytes()).hexdigest()==approval["scope_sha256"]
old = path.read_bytes()
ledger = json.loads(old)
policy = ledger["production_focused_plan_20261106"]["allowance_replacement_20261108"]
balance = policy["close_20261109"]
assert ledger["candidate_attempts_used"] == ledger["candidate_attempts_max"] == 23
assert balance["comparison_layouts_used_cumulative"] == 202 and policy["comparison_layouts_cumulative_ceiling"] == 162
assert balance["comparison_layouts_remaining"] == 0 and balance["new_output_bytes_remaining"] == 1843754326
assert "pilot_attempt24_release" not in ledger
backup = D/"before_release_ledger.json"
if not backup.exists():
    with backup.open("xb") as stream:
        stream.write(old)
assert backup.read_bytes() == old
ledger["candidate_attempts_max"] = 24
policy["comparison_layouts_cumulative_ceiling"] += 1
balance["comparison_layouts_remaining"] = 1
ledger["pilot_attempt24_release"] = dict(decision="D-58", state="RELEASED", approval=str(D/"APPROVAL.json"),
    attempt=24, layouts=1, owned_seconds=900, existing_bytes_reserved=350000000,
    new_output_bytes_credited=0, automatic_retries=0)
raw = (json.dumps(ledger, indent=2, ensure_ascii=False)+"\n").encode("utf8")
if b"\r\n" in old: raw=raw.replace(b"\n",b"\r\n")
if old.startswith(b"\xef\xbb\xbf"):raw=b"\xef\xbb\xbf"+raw
tmp=path.with_suffix(".jp21-release.tmp")
with tmp.open("xb") as stream:
    stream.write(raw)
    stream.flush()
    os.fsync(stream.fileno())
assert path.read_bytes()==old
os.replace(tmp,path)
print("D-58 released attempt 24 and one layout. Storage credit 0.")
