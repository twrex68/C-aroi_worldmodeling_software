"""Bind stage acceptance to the exact structural completion bundle.

REUSE CHECK (18 October 2026): searched the code inventory, generation registry,
S13 plan and handoff, and scripts for completion, acceptance and provenance.
The closest assets are s13_complete_v2.py (extended here), c1_tracked_run_v2.py
(producer evidence), and the planned but absent c1_final_acceptance_v1. The
tracker does not decide scientific acceptance; this patch adds no rival gate.
"""
from hashlib import sha256
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "s13_complete_v2.py"
TARGET = SCRIPTS / "s13_complete_v3.py"
EXPECTED = "d9bf0c2d2262ad9ae4ea179de38f63ac9dc22d81b88b2cc4c3b8c75376d3268e"


def replace_once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit(f"REFUSED: v2 anchor count {body.count(old)} for {old[:72]!r}")
    return body.replace(old, new)


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: v2 parent differs from pinned source")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = replace_once(body,
        "# s13_complete_v2: exact identities and independent-acceptance hold.",
        "# s13_complete_v3: exact identities and acceptance bundle binding.")
    body = replace_once(body,
        "# REUSE CHECK: _s12_patchers/make_s13_complete_v2.py and",
        "# REUSE CHECK: _s12_patchers/make_s13_complete_v3.py and")
    body = replace_once(body,
        "s13_complete_v2.py -- same-line fail-closed completion and acceptance checks.",
        "s13_complete_v3.py -- same-line acceptance bundle binding.")
    body = replace_once(body,
        "        state, changed = validate_acceptance(stage_dir)",
        "        state, changed = validate_acceptance(stage_dir, expected_outputs=record.get(\"output_hashes\"), require_complete=True)")
    body = replace_once(body,
        "def validate_acceptance(stage_dir):",
        "def validate_acceptance(stage_dir, *, expected_outputs=None, require_complete=False):")
    body = replace_once(body,
        "    changed = []\n    for name, info in members.items():",
        '''    changed = []
    if require_complete:
        complete_path = (stage_dir / COMPLETE_NAME).resolve()
        expected = {complete_path: sha256_file(complete_path)} if complete_path.is_file() else {}
        if not expected:
            changed.append("COMPLETE.json missing")
        if not isinstance(expected_outputs, dict) or not expected_outputs:
            changed.append("stage outputs absent")
        else:
            for name, digest in expected_outputs.items():
                if not isinstance(name, str) or not name or not isinstance(digest, str):
                    changed.append("invalid stage output identity")
                    continue
                path = _resolve_output_path(stage_dir, name).resolve()
                if not path.is_relative_to(stage_dir.resolve()):
                    changed.append(f"output outside stage directory: {name}")
                    continue
                if path in expected and expected[path] != digest:
                    changed.append(f"conflicting output identity: {name}")
                expected[path] = digest
        accepted = {}
        for name, info in members.items():
            if not isinstance(info, dict) or not isinstance(info.get("path"), str):
                continue
            path = Path(info["path"])
            if not path.is_absolute():
                path = stage_dir / path
            path = path.resolve()
            if path in accepted and accepted[path] != info.get("sha256"):
                changed.append(f"conflicting acceptance member: {name}")
            accepted[path] = info.get("sha256")
        for path, digest in expected.items():
            if accepted.get(path) != digest:
                changed.append(f"acceptance omits or misbinds {path.name}")
    for name, info in members.items():''')
    body = replace_once(body,
        '        path = Path(info.get("path", ""))\n        if not path.exists():',
        '''        raw_path = info.get("path")
        if not isinstance(raw_path, str) or not raw_path:
            changed.append(name)
            continue
        path = Path(raw_path)
        if not path.is_absolute():
            path = stage_dir / path
        if not path.is_file():''')
    body = replace_once(body,
        '    return STATE_VALID, []\n',
        '    return STATE_VALID, []\n')
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: v3 target exists with different content")
    else:
        TARGET.write_text(body, encoding="utf-8", newline="\n")
    print(f"v3 sha256 {sha256(TARGET.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
