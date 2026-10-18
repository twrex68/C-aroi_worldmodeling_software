"""
s13_complete_v1.py -- candidate completion-record semantics (Cëaroi S13 W0.5 proof 4).

Plan: CEAROI_S13_FINAL_TERRAIN_PLAN_2026-10-03.md r2 §5.0 proof 4, §7, Appendix A4.
Codex review findings A10/P9: chain v3's step() (c1_s12_medium_chain_v3.py) treats
`Path(HERE / out).exists()` as "this stage is done" -- a directory that exists for any
reason (a partial write, a stale run, a cold-moved-away generation with only a pointer
stub left behind) is wrongly accepted as a finished stage and skipped. This module is a
CANDIDATE replacement check (`stage_reusable`) for chain v4 to call instead of that bare
`.exists()` test. It is scratch/candidate code only: nothing here is installed, and it
does not touch any tracked script, chain, or archive.

Everything below is bookkeeping schema, not a modeling decision: field names, the
"COMPLETE" status string, the moved-pointer filename, and the ACCEPTANCE states are all
[PROPOSED] -- the author has not ruled on this schema (plan r2 §7 asks for it at the next
review). No gate is relaxed and no gate semantics are added beyond what the brief states:
"ok" requires every named gate to be non-false; this module invents no new gate meaning.

COMPLETE.json is written atomically: the record is written to a temp file in the same
directory (same filesystem -> os.replace is atomic on both Windows and POSIX) and only
then swapped into place with os.replace. A reader can therefore never observe a partially
written COMPLETE.json; the worst case after a crash mid-write is a leftover
COMPLETE.json.tmp beside a MISSING COMPLETE.json, which validate_complete reports as not
reusable (case f).
"""
import hashlib
import json
import os
import time
from pathlib import Path

SCHEMA_COMPLETE = "cearoi_complete_v1"          # [PROPOSED]
SCHEMA_ACCEPTANCE = "cearoi_acceptance_v1"      # [PROPOSED]
COMPLETE_NAME = "COMPLETE.json"
TMP_SUFFIX = ".tmp"
ACCEPTANCE_NAME = "ACCEPTANCE.json"
MOVED_NAME = "MOVED_TO_F.json"                  # [PROPOSED] cold-move pointer stub (A4)

STATUS_COMPLETE = "COMPLETE"                    # the only status write_complete emits
STATE_REVIEW_PENDING = "REVIEW_PENDING"         # [PROPOSED]
STATE_VALID = "VALID"
STATE_INVALIDATED = "INVALIDATED"


def sha256_file(path) -> str:
    """Streaming sha256 of a file's bytes (does not load the whole file in memory)."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _atomic_write_json(final_path: Path, record: dict) -> Path:
    final_path = Path(final_path)
    final_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = final_path.with_name(final_path.name + TMP_SUFFIX)
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(record, f, indent=2, sort_keys=True)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp_path, final_path)  # atomic swap on win32 (MoveFileExW) and POSIX
    return final_path


def write_complete(stage_dir, *, schema=SCHEMA_COMPLETE, generation_id, status,
                    input_hashes: dict, code_hashes: dict, parameters: dict, seeds,
                    output_hashes: dict, shapes: dict, completed_stages: list,
                    dependency_bundle: dict, acceptance_state, gates: dict = None):
    """Write stage_dir/COMPLETE.json atomically (tmp file + os.replace).

    `output_hashes` keys are filenames; relative names resolve against stage_dir,
    absolute paths are kept as given. `gates` is optional [PROPOSED]: a dict of
    gate-name -> bool; validate_complete fails the record if any value is False.
    Returns the Path written.
    """
    stage_dir = Path(stage_dir)
    record = dict(
        schema=schema,
        generation_id=generation_id,
        status=status,
        written_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        input_hashes=dict(input_hashes),
        code_hashes=dict(code_hashes),
        parameters=dict(parameters),
        seeds=seeds,
        output_hashes=dict(output_hashes),
        shapes=dict(shapes),
        completed_stages=list(completed_stages),
        dependency_bundle=dict(dependency_bundle),
        acceptance_state=acceptance_state,
        gates=dict(gates or {}),
    )
    return _atomic_write_json(stage_dir / COMPLETE_NAME, record)


def _resolve_output_path(stage_dir: Path, name: str) -> Path:
    p = Path(name)
    return p if p.is_absolute() else (stage_dir / p)


def validate_complete(stage_dir, current_input_hashes: dict, current_code_hashes: dict):
    """Returns (ok: bool, reasons: list[str]).

    ok is True only if: COMPLETE.json exists and parses as JSON; status ==
    "COMPLETE"; every input/code hash supplied by the caller equals the hash
    recorded in COMPLETE.json; every file named in output_hashes exists AND its
    current sha256 matches the recorded one; and no gates field is False.
    Never raises -- any read/parse failure is reported as a reason, not an
    exception (case f).
    """
    stage_dir = Path(stage_dir)
    complete_path = stage_dir / COMPLETE_NAME
    tmp_path = stage_dir / (COMPLETE_NAME + TMP_SUFFIX)
    reasons = []

    if not complete_path.exists():
        if tmp_path.exists():
            return False, ["no COMPLETE.json (a .tmp file is present: a prior write never finished)"]
        return False, ["no COMPLETE.json"]

    try:
        with open(complete_path, "r", encoding="utf-8") as f:
            record = json.load(f)
    except (json.JSONDecodeError, OSError, UnicodeDecodeError) as e:
        return False, [f"COMPLETE.json unreadable/corrupt: {e.__class__.__name__}: {e}"]

    if not isinstance(record, dict):
        return False, ["COMPLETE.json did not parse to an object"]

    if record.get("schema") != SCHEMA_COMPLETE:
        reasons.append("completion schema missing or unsupported")
    if not isinstance(record.get("generation_id"), str) or not record["generation_id"]:
        reasons.append("generation id missing")

    if record.get("status") != STATUS_COMPLETE:
        reasons.append(f"status is {record.get('status')!r}, not {STATUS_COMPLETE!r}")

    gates = record.get("gates") or {}
    if not isinstance(gates, dict) or not gates:
        reasons.append("no named completion gates")
        gates = {}
    red = sorted(k for k, v in gates.items() if v is not True)
    if red:
        reasons.append(f"red gate(s): {red}")

    rec_inputs = record.get("input_hashes") or {}
    for name, cur_hash in (current_input_hashes or {}).items():
        rec_hash = rec_inputs.get(name)
        if rec_hash is None:
            reasons.append(f"input {name!r} has no recorded hash")
        elif rec_hash != cur_hash:
            reasons.append(f"input {name!r} hash is stale (changed since COMPLETE.json was written)")

    rec_code = record.get("code_hashes") or {}
    for name, cur_hash in (current_code_hashes or {}).items():
        rec_hash = rec_code.get(name)
        if rec_hash is None:
            reasons.append(f"code {name!r} has no recorded hash")
        elif rec_hash != cur_hash:
            reasons.append(f"code {name!r} hash is stale (changed since COMPLETE.json was written)")

    rec_outputs = record.get("output_hashes") or {}
    if not isinstance(rec_outputs, dict) or not rec_outputs:
        reasons.append("no named output hashes")
        rec_outputs = {}
    for name, rec_hash in rec_outputs.items():
        out_path = _resolve_output_path(stage_dir, name)
        if not out_path.exists():
            reasons.append(f"output file missing: {name}")
            continue
        try:
            actual = sha256_file(out_path)
        except OSError as e:
            reasons.append(f"output file unreadable: {name} ({e.__class__.__name__})")
            continue
        if actual != rec_hash:
            reasons.append(f"output file hash mismatch: {name}")

    return (len(reasons) == 0), reasons


def stage_reusable(stage_dir, current_input_hashes: dict = None, current_code_hashes: dict = None):
    """The single entry chain v4 calls instead of `Path(out).exists()`.

    Returns (reusable: bool, reasons: list[str]). A directory that holds only a
    MOVED_TO_F.json pointer (the generation was cold-moved to the archive/F:) and
    no COMPLETE.json is reported as not reusable with reason "moved" rather than
    being treated as a present-but-unvalidated output.
    """
    stage_dir = Path(stage_dir)
    if not stage_dir.exists():
        return False, ["stage directory does not exist"]
    complete_path = stage_dir / COMPLETE_NAME
    moved_path = stage_dir / MOVED_NAME
    if moved_path.exists() and not complete_path.exists():
        return False, ["moved"]
    return validate_complete(stage_dir, current_input_hashes or {}, current_code_hashes or {})


def acceptance_stub(stage_dir, bundle: dict):
    """Hash every member file of `bundle` (member name -> file path) and write
    stage_dir/ACCEPTANCE.json with state REVIEW_PENDING.

    [PROPOSED API NOTE] the brief gives this as `acceptance_stub(bundle: dict)`
    paired with `validate_acceptance(dir)`. For the second call to re-hash the
    same bundle from a bare directory, the first call must record where the
    bundle's members live; `stage_dir` is therefore an explicit first argument
    here (ACCEPTANCE.json itself carries each member's path, so validate_acceptance
    needs only the directory it was written into). See the final report's API
    notes for the alternative considered (a `_dir` key inside `bundle`).
    """
    stage_dir = Path(stage_dir)
    members = {}
    for name, path in bundle.items():
        path = Path(path)
        members[name] = dict(path=str(path), sha256=sha256_file(path))
    record = dict(
        schema=SCHEMA_ACCEPTANCE,
        state=STATE_REVIEW_PENDING,
        written_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        members=members,
    )
    return _atomic_write_json(stage_dir / ACCEPTANCE_NAME, record)


def validate_acceptance(stage_dir):
    """Re-hash the bundle recorded in stage_dir/ACCEPTANCE.json.

    Returns (state, changed): state is "VALID" with changed == [] when every
    member's current sha256 still matches the recorded one; otherwise
    "INVALIDATED" with changed listing exactly the member names whose file is
    missing or whose hash no longer matches. Never raises.
    """
    stage_dir = Path(stage_dir)
    acc_path = stage_dir / ACCEPTANCE_NAME
    if not acc_path.exists():
        return STATE_INVALIDATED, ["ACCEPTANCE.json missing"]
    try:
        with open(acc_path, "r", encoding="utf-8") as f:
            record = json.load(f)
    except (json.JSONDecodeError, OSError, UnicodeDecodeError) as e:
        return STATE_INVALIDATED, [f"ACCEPTANCE.json unreadable/corrupt: {e.__class__.__name__}"]

    changed = []
    for name, info in (record.get("members") or {}).items():
        path = Path(info.get("path", ""))
        if not path.exists():
            changed.append(name)
            continue
        try:
            actual = sha256_file(path)
        except OSError:
            changed.append(name)
            continue
        if actual != info.get("sha256"):
            changed.append(name)

    if changed:
        return STATE_INVALIDATED, sorted(changed)
    return STATE_VALID, []
