"""Require a caller-trusted independent gate contract before stage reuse.

REUSE CHECK (18 October 2026): searched the code inventory, generation
registry, S13 plan and scripts for final acceptance and independent checkers.
Closest assets: s13_complete_v3.py (extended), c1_tracked_run_v2.py (hashes
producer outputs, not science), and the planned c1_final_acceptance_v1.py
(absent). This repair prevents the existing helper accepting invented gate names;
it does not invent physical thresholds or replace the planned checker.
"""
from hashlib import sha256
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "s13_complete_v3.py"
TARGET = SCRIPTS / "s13_complete_v4.py"
EXPECTED = "3c02e73cb3d6816586a9807bb71f3131512b0337ce661d30dea90d553753657a"


def replace_once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit(f"REFUSED: v3 anchor count {body.count(old)} for {old[:72]!r}")
    return body.replace(old, new)


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: v3 parent differs from pinned source")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = replace_once(body,
        "# s13_complete_v3: exact identities and acceptance bundle binding.",
        "# s13_complete_v4: exact identities, bundle binding and trusted gate contract.")
    body = replace_once(body,
        "# REUSE CHECK: _s12_patchers/make_s13_complete_v3.py and",
        "# REUSE CHECK: _s12_patchers/make_s13_complete_v4.py and")
    body = replace_once(body,
        "s13_complete_v3.py -- same-line acceptance bundle binding.",
        "s13_complete_v4.py -- same-line trusted independent-gate contract hold.")
    body = replace_once(body,
        '''def stage_reusable(stage_dir, current_input_hashes: dict = None, current_code_hashes: dict = None,
                   *, require_accepted=True):''',
        '''def stage_reusable(stage_dir, current_input_hashes: dict = None, current_code_hashes: dict = None,
                   *, require_accepted=True, gate_contract=None):''')
    body = replace_once(body,
        '''        state, changed = validate_acceptance(stage_dir, expected_outputs=record.get("output_hashes"), require_complete=True)''',
        '''        state, changed = validate_acceptance(stage_dir, expected_outputs=record.get("output_hashes"),
                                             require_complete=True, gate_contract=gate_contract)''')
    body = replace_once(body,
        '''def validate_acceptance(stage_dir, *, expected_outputs=None, require_complete=False):''',
        '''def validate_acceptance(stage_dir, *, expected_outputs=None, require_complete=False,
                        gate_contract=None):''')
    anchor = '''    members = record.get("members")
    if not isinstance(members, dict) or not members:
        return STATE_INVALIDATED, ["acceptance members absent"]
    changed = []'''
    replacement = '''    members = record.get("members")
    if not isinstance(members, dict) or not members:
        return STATE_INVALIDATED, ["acceptance members absent"]
    # The caller must supply a reviewed, stage-specific contract. A self-declared
    # list of all-true gate names in ACCEPTANCE.json is never authority.
    if not isinstance(gate_contract, dict) or gate_contract.get("status") != "QUALIFIED":
        return STATE_INVALIDATED, ["qualified independent gate contract not supplied"]
    required = gate_contract.get("gates")
    if not isinstance(required, dict) or not required:
        return STATE_INVALIDATED, ["qualified contract has no required gates"]
    contract_hash = hashlib.sha256(json.dumps(gate_contract, sort_keys=True,
                                            separators=(",", ":")).encode("utf-8")).hexdigest()
    if record.get("gate_contract_sha256") != contract_hash:
        return STATE_INVALIDATED, ["acceptance gate contract identity mismatch"]
    if set(gates) != set(required):
        return STATE_INVALIDATED, ["acceptance gate names differ from required contract"]
    evidence = record.get("gate_evidence")
    if not isinstance(evidence, dict) or set(evidence) != set(required):
        return STATE_INVALIDATED, ["independent gate evidence missing or extra"]
    for gate_id, specification in required.items():
        proof = evidence.get(gate_id)
        if not isinstance(specification, dict) or not isinstance(proof, dict):
            return STATE_INVALIDATED, [f"malformed independent gate: {gate_id}"]
        checker_hash = specification.get("checker_sha256")
        if not isinstance(checker_hash, str) or len(checker_hash) != 64:
            return STATE_INVALIDATED, [f"checker identity absent: {gate_id}"]
        if proof.get("checker_sha256") != checker_hash:
            return STATE_INVALIDATED, [f"checker identity mismatch: {gate_id}"]
        checker_path = Path(proof.get("checker_path", ""))
        report_path = Path(proof.get("report_path", ""))
        if not checker_path.is_absolute():
            checker_path = stage_dir / checker_path
        if not report_path.is_absolute():
            report_path = stage_dir / report_path
        if not checker_path.is_file() or not report_path.is_file():
            return STATE_INVALIDATED, [f"checker or report missing: {gate_id}"]
        try:
            if sha256_file(checker_path) != checker_hash or sha256_file(report_path) != proof.get("report_sha256"):
                return STATE_INVALIDATED, [f"checker or report changed: {gate_id}"]
            report = json.loads(report_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            return STATE_INVALIDATED, [f"gate report unreadable: {gate_id}"]
        if (not isinstance(report, dict) or report.get("criterion_id") != gate_id
                or report.get("passed") is not True
                or report.get("contract_sha256") != contract_hash):
            return STATE_INVALIDATED, [f"gate report does not prove pass: {gate_id}"]
    changed = []'''
    body = replace_once(body, anchor, replacement)
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: v4 target exists with different content")
    else:
        TARGET.write_text(body, encoding="utf-8", newline="\n")
    print(f"v4 sha256 {sha256(TARGET.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
