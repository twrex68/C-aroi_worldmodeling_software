"""Patch the installed S13 completion helper to a fail-closed v2.

REUSE CHECK (18 October 2026): searched the code inventory, generation registry,
production scripts and LP reuse handoff for completion, acceptance and dependency
hashing. The closest assets are s13_complete_v1 (the module extended here),
c1_s12_medium_chain_v5 (its current caller), and c1_tracked_run_v2 (provenance).
None needs a parallel implementation. This patch retains v1's record layout and
atomic write; it strengthens exact identity and review-state checks.
"""
from hashlib import sha256
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "s13_complete_v1.py"
TARGET = SCRIPTS / "s13_complete_v2.py"
EXPECTED = "f780e83221918f5169882678dd0e02656ee09d3a48bc215a457b2a751c0caf60"
PREVIOUS_TARGET = "46835f8cc99a278d3e2824f7a2683f3722b2e8ccb7abffb11b740cd5a425972b"


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise SystemExit(f"REFUSED: parent anchor count {text.count(old)} for {old[:70]!r}")
    return text.replace(old, new)


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: v1 parent differs from pinned source")
    text = raw.decode("utf-8")
    text = '''# s13_complete_v2: exact identities and independent-acceptance hold.\n# REUSE CHECK: _s12_patchers/make_s13_complete_v2.py and\n# ChatGPT/world_model/LP_REUSE_CHECK_2026-10-18.md.\n''' + text
    text = replace_once(text,
        's13_complete_v1.py -- candidate completion-record semantics (Cëaroi S13 W0.5 proof 4).',
        's13_complete_v2.py -- same-line fail-closed completion and acceptance checks.')
    text = replace_once(text,
        'This module is a\nCANDIDATE replacement check (`stage_reusable`) for chain v4 to call instead of that bare\n`.exists()` test. It is scratch/candidate code only: nothing here is installed, and it\ndoes not touch any tracked script, chain, or archive.',
        'This version supplies exact identity and accepted-state checks for the held\nmedium chain v6. It does not qualify any terrain stage for execution or reuse.')
    text = replace_once(text,
        'every input/code hash supplied by the caller equals the hash\n    recorded in COMPLETE.json;',
        'the caller supplies exactly the recorded input/code identities and hashes;')
    text = replace_once(text,
        'Returns (state, changed): state is "VALID" with changed == [] when every\n    member\'s current sha256 still matches the recorded one; otherwise',
        'Returns (state, changed): state is "VALID" only for a VALID record with\n    nonempty true gates and unchanged members; otherwise')
    anchor = "def validate_complete(stage_dir, current_input_hashes: dict, current_code_hashes: dict):"
    helper = '''def _compare_exact_hashes(label, recorded, current, reasons):
    """Reject omitted as well as changed identities; no subset comparison."""
    if current is None:
        reasons.append(f"{label} current identity set not supplied")
        return
    if not isinstance(recorded, dict) or not isinstance(current, dict):
        reasons.append(f"{label} identities must be dictionaries")
        return
    missing = sorted(set(current) - set(recorded))
    extra = sorted(set(recorded) - set(current))
    if missing:
        reasons.append(f"{label} missing recorded identities: {missing}")
    if extra:
        reasons.append(f"{label} unverified recorded identities: {extra}")
    for name in sorted(set(current) & set(recorded)):
        if recorded[name] != current[name]:
            reasons.append(f"{label} {name!r} hash is stale")


''' + anchor
    text = replace_once(text, anchor, helper)
    text = replace_once(text,
        '''    if not isinstance(record.get("generation_id"), str) or not record["generation_id"]:
        reasons.append("generation id missing")
''',
        '''    if record.get("generation_id") != stage_dir.name:
        reasons.append("generation id differs from stage directory")
''')
    start = text.index('    rec_inputs = record.get("input_hashes") or {}')
    end = text.index('    rec_outputs = record.get("output_hashes") or {}', start)
    text = text[:start] + '''    _compare_exact_hashes("input", record.get("input_hashes"), current_input_hashes, reasons)
    _compare_exact_hashes("code", record.get("code_hashes"), current_code_hashes, reasons)

''' + text[end:]
    text = replace_once(text,
        '    for name, rec_hash in rec_outputs.items():\n        out_path = _resolve_output_path(stage_dir, name)',
        '''    for name, rec_hash in rec_outputs.items():
        if not isinstance(name, str) or not name or not isinstance(rec_hash, str):
            reasons.append("invalid output identity or hash")
            continue
        out_path = _resolve_output_path(stage_dir, name)
        if not out_path.resolve().is_relative_to(stage_dir.resolve()):
            reasons.append(f"output outside stage directory: {name}")
            continue''')
    text = replace_once(text,
        '''def stage_reusable(stage_dir, current_input_hashes: dict = None, current_code_hashes: dict = None):''',
        '''def stage_reusable(stage_dir, current_input_hashes: dict = None, current_code_hashes: dict = None,
                   *, require_accepted=True):''')
    text = replace_once(text,
        '''    return validate_complete(stage_dir, current_input_hashes or {}, current_code_hashes or {})''',
        '''    ok, reasons = validate_complete(stage_dir, current_input_hashes, current_code_hashes)
    if require_accepted:
        try:
            record = json.loads(complete_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            return False, reasons or ["completion record unreadable"]
        if not isinstance(record, dict):
            return False, reasons or ["completion record is not an object"]
        if record.get("acceptance_state") != STATE_VALID:
            reasons.append("scientific acceptance is not VALID")
        state, changed = validate_acceptance(stage_dir)
        if state != STATE_VALID:
            reasons.extend(f"scientific acceptance: {item}" for item in changed)
    return (ok and not reasons), reasons''')
    text = replace_once(text,
        '''    changed = []
    for name, info in (record.get("members") or {}).items():''',
        '''    if not isinstance(record, dict) or record.get("schema") != SCHEMA_ACCEPTANCE or record.get("state") != STATE_VALID:
        return STATE_INVALIDATED, ["acceptance record is not VALID"]
    gates = record.get("gates")
    if not isinstance(gates, dict) or not gates or any(v is not True for v in gates.values()):
        return STATE_INVALIDATED, ["independent scientific gates absent or red"]
    members = record.get("members")
    if not isinstance(members, dict) or not members:
        return STATE_INVALIDATED, ["acceptance members absent"]
    changed = []
    for name, info in members.items():
        if not isinstance(name, str) or not isinstance(info, dict):
            changed.append(str(name))
            continue''')
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") == text:
            pass
        elif sha256(TARGET.read_bytes()).hexdigest() == PREVIOUS_TARGET:
            TARGET.write_text(text, encoding="utf-8")
        else:
            raise SystemExit("REFUSED: v2 target exists with different content")
    else:
        TARGET.write_text(text, encoding="utf-8")
    print(f"v2 sha256 {sha256(TARGET.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
