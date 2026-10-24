"""Make malformed gate evidence fail closed without raising.

REUSE CHECK (18 October 2026): reviewed s13_complete_v4.py, the S13 planned
acceptance contract, tracked provenance and existing checker outputs. V4 is the
same helper and already has the trusted contract boundary; no parallel checker
is needed. This patch repairs its malformed-record failure behavior only.
"""
from hashlib import sha256
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "s13_complete_v4.py"
TARGET = SCRIPTS / "s13_complete_v5.py"
EXPECTED = "af15f26e0256e7fa1ee109dec8f80fa300df7ca71ba577c7a38c6b2bd01c406f"


def replace_once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit(f"REFUSED: v4 anchor count {body.count(old)} for {old[:72]!r}")
    return body.replace(old, new)


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: v4 parent differs from pinned source")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = replace_once(body,
        "# s13_complete_v4: exact identities, bundle binding and trusted gate contract.",
        "# s13_complete_v5: exact identities, bundle binding and fail-closed gate contract.")
    body = replace_once(body,
        "# REUSE CHECK: _s12_patchers/make_s13_complete_v4.py and",
        "# REUSE CHECK: _s12_patchers/make_s13_complete_v5.py and")
    body = replace_once(body,
        "s13_complete_v4.py -- same-line trusted independent-gate contract hold.",
        "s13_complete_v5.py -- same-line malformed-evidence refusal.")
    body = replace_once(body,
        '''    contract_hash = hashlib.sha256(json.dumps(gate_contract, sort_keys=True,
                                            separators=(",", ":")).encode("utf-8")).hexdigest()''',
        '''    try:
        canonical = json.dumps(gate_contract, sort_keys=True, separators=(",", ":"), allow_nan=False)
    except (TypeError, ValueError):
        return STATE_INVALIDATED, ["qualified gate contract is not canonical JSON"]
    contract_hash = hashlib.sha256(canonical.encode("utf-8")).hexdigest()''')
    body = replace_once(body,
        '''        checker_path = Path(proof.get("checker_path", ""))
        report_path = Path(proof.get("report_path", ""))''',
        '''        checker_raw = proof.get("checker_path")
        report_raw = proof.get("report_path")
        if not isinstance(checker_raw, str) or not checker_raw or not isinstance(report_raw, str) or not report_raw:
            return STATE_INVALIDATED, [f"checker or report path absent: {gate_id}"]
        checker_path = Path(checker_raw)
        report_path = Path(report_raw)''')
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: v5 target exists with different content")
    else:
        TARGET.write_text(body, encoding="utf-8", newline="\n")
    print(f"v5 sha256 {sha256(TARGET.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
