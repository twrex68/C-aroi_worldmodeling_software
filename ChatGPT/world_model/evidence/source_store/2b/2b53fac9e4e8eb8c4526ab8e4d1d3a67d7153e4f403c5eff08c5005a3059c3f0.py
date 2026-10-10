"""Recover exact intermediate fixture sources from Git and known saved edits.

Historical foundation-check recovery only. No source is executed. Every recovered
byte sequence must match a hash already recorded by the check before storage.
Transforms reconstruct specific edits, never alter a model or waive a hash.
"""
from pathlib import Path
import hashlib
import os
import subprocess
import sys

PACKAGE = Path(__file__).resolve().parents[1]
ROOT = PACKAGE.parents[1]
sys.path.insert(0, str(PACKAGE.parent))
from world_model.safe_io import file_identity, load_json, write_new_json


def main():
    candidates = {}

    def add(raw, basis):
        if isinstance(raw, str):
            raw = raw.encode("utf-8")
        candidates[hashlib.sha256(raw).hexdigest()] = (raw, basis)

    initial = {}
    for p in PACKAGE.rglob("*.py"):
        if "source_store" in p.parts:
            continue
        add(p.read_bytes(), "current working source: " + p.relative_to(PACKAGE).as_posix())
        relative = p.relative_to(ROOT).as_posix()
        r = subprocess.run(["git", "show", "401f228:" + relative], cwd=ROOT, capture_output=True, check=False)
        if r.returncode == 0:
            initial[p.relative_to(PACKAGE).as_posix()] = r.stdout.decode("utf-8")
            add(r.stdout, "Git 401f228: " + relative)

    def replace_once(text, old, new):
        if text.count(old) != 1:
            raise ValueError("Recovery template mismatch: " + old[:60])
        return text.replace(old, new, 1)

    c2 = replace_once(initial["contracts.py"],
        'def exact_keys(value: Any, keys: set[str], where: str) -> dict:\n',
        'def exact_keys(value: Any, keys: set[str], where: str) -> dict:\n'
        '    if isinstance(value, dict) and any(not isinstance(key, str) for key in value):\n'
        '        raise ContractError(f"{where}: object keys must be strings")\n')
    add(c2, "401f228 contracts + recorded exact-key guard")
    cat2 = replace_once(initial["catalog.py"],
        'from .contracts import ContractError, WorldSpec, exact_keys, identifier, nonempty\n',
        'from .contracts import ContractError, WorldSpec, exact_keys, identifier, nonempty, positive_int\n')
    cat2 = replace_once(cat2,
        '    """Verify all selected references; preserve each failure without promotion."""\n',
        '    """Verify all selected references; preserve each failure without promotion."""\n'
        '    positive_int(max_payload_bytes, "max_payload_bytes")\n')
    add(cat2, "401f228 catalogue + recorded payload-budget guard")
    io2 = replace_once(initial["safe_io.py"],
        'def array_headers(path: Path, *, max_payload_bytes: int) -> list[dict]:\n',
        'def array_headers(path: Path, *, max_payload_bytes: int) -> list[dict]:\n'
        '    """Convert corrupt ZIP metadata into a normal contract refusal."""\n'
        '    try:\n'
        '        return _array_headers(path, max_payload_bytes=max_payload_bytes)\n'
        '    except zipfile.BadZipFile as exc:\n'
        '        raise ContractError(f"Invalid NPZ archive: {path}") from exc\n\n\n'
        'def _array_headers(path: Path, *, max_payload_bytes: int) -> list[dict]:\n')
    add(io2, "401f228 safe_io + recorded corrupt-ZIP refusal")
    io3 = replace_once(io2,
        '                          parse_constant=lambda value: _reject_constant(value))\n',
        '                          parse_constant=lambda value: _reject_constant(value), parse_float=_finite_float)\n')
    io3 = replace_once(io3,
        'def _reject_constant(value):\n    raise ContractError(f"JSON: nonfinite constant {value}")\n',
        'def _reject_constant(value):\n    raise ContractError(f"JSON: nonfinite constant {value}")\n\n\n'
        'def _finite_float(value):\n    parsed = float(value)\n    if not math.isfinite(parsed):\n'
        '        raise ContractError("JSON: overflowing/nonfinite numeric literal")\n    return parsed\n')
    add(io3, "safe_io v2 + recorded finite-float guard before path refactor")

    cli3 = (PACKAGE / "__main__.py").read_text(encoding="utf-8")
    shown_start = cli3.index('        shown = result\n')
    shown_end = cli3.index('        return 0 if', shown_start)
    cli3 = cli3[:shown_start] + '        print(json.dumps(result, ensure_ascii=False))\n' + cli3[shown_end:]
    add(cli3, "current CLI without subsequently added compact report display")

    completion4 = (PACKAGE / "completion.py").read_text(encoding="utf-8")
    for old, new in (("not 1 <= len(outputs) <= 512", "not outputs"),
                     ("not 1 <= len(values) <= 512", "not values"),
                     ("not 1 <= len(gates) <= 128", "not gates")):
        completion4 = replace_once(completion4, old, new)
    completion4 = replace_once(completion4,
        '    base = Path(artifact_root).resolve(strict=True)\n'
        '    if not path.resolve().is_relative_to(base):\n'
        '        raise ContractError("Completion publication must remain inside the supplied artifact root")\n', '')
    add(completion4, "recorded completion v4 before bounds/publication-root guards")
    completion3 = replace_once(completion4,
        'from .contracts import ArrayHeader, ContractError, exact_keys, identifier, nonempty, positive_int\n',
        'from .contracts import ContractError, exact_keys, identifier, nonempty, positive_int\n')
    completion3 = replace_once(completion3,
        'from .safe_io import array_headers, file_identity, load_json, relative_asset_path, resolve_asset\n',
        'from .safe_io import array_headers, file_identity, load_json, resolve_asset\n')
    completion3 = replace_once(completion3, '        for name in outputs:\n            relative_asset_path(name)\n', '')
    completion3 = replace_once(completion3,
        '            parsed_headers = [ArrayHeader.from_dict(value) for value in values]\n'
        '            members = [h.member for h in parsed_headers]\n'
        '            if len(set(members)) != len(members) or (Path(path).suffix == ".npy" and members != [None]):\n'
        '                raise ContractError(f"{path}: invalid or duplicate expected array members")\n', '')
    add(completion3, "recorded initial completion before immutable array/path contracts")

    tests2 = (PACKAGE / "tests/test_contracts.py").read_text(encoding="utf-8").replace(', \'{"x":1e999}\'', '')
    add(tests2, "recorded 15-case contracts before exponent-overflow fixture")
    tests4 = (PACKAGE / "tests/test_completion.py").read_text(encoding="utf-8")
    first = tests4.index('    def test_publication_cannot_escape_the_artifact_root')
    last = tests4.index('    def test_leftover_temp_file_is_not_completion', first)
    tests4 = tests4[:first] + tests4[last:]
    add(tests4, "recorded completion fixtures v4 before final two cases")
    tests3 = tests4.replace('\nUNSUPPLIED = object()\n', '')
    tests3 = replace_once(tests3, 'def verdict(self, record=UNSUPPLIED, expected=None):', 'def verdict(self, record=None, expected=None):')
    tests3 = replace_once(tests3, 'self.record if record is UNSUPPLIED else record,', 'self.record if record is None else record,')
    tests3 = replace_once(tests3,
        '        with self.assertRaises(ContractError):\n            StageContract.from_dict(doc)\n'
        '        record = deepcopy(self.record)\n        record["artifacts"][1]["path"] = "../outside.json"\n'
        '        self.assertFalse(self.verdict(record)["record_valid"])\n',
        '        expected = StageContract.from_dict(doc)\n        record = deepcopy(self.record)\n'
        '        record["dependency_signature"] = expected.signature\n'
        '        record["artifacts"][1]["path"] = "../outside.json"\n'
        '        record["gates"]["finite"]["evidence"] = "../outside.json"\n'
        '        self.assertFalse(self.verdict(record, expected)["record_valid"])\n')
    add(tests3, "recorded initial completion harness including null-sentinel failure")

    required = {}
    for report_path in sorted((PACKAGE / "evidence").glob("*.json")):
        doc = load_json(report_path)
        for row in doc.get("code_identity", []):
            required.setdefault(row["sha256"], []).append({"report": report_path.name, "path": row["path"], "bytes": row["bytes"]})
    missing = sorted(set(required) - set(candidates))
    stored = []
    if not missing:
        for digest, references in sorted(required.items()):
            raw, basis = candidates[digest]
            if any(row["bytes"] != len(raw) for row in references):
                raise ValueError("Recovered source size mismatch")
            target = PACKAGE / "evidence/source_store" / digest[:2] / (digest + ".py")
            target.parent.mkdir(parents=True, exist_ok=True)
            try:
                with target.open("xb") as stream:
                    stream.write(raw)
                    stream.flush()
                    os.fsync(stream.fileno())
            except FileExistsError:
                if file_identity(target)["sha256"] != digest:
                    raise ValueError("Existing source snapshot mismatch")
            if file_identity(target)["sha256"] != digest:
                raise ValueError("Recovered source failed readback")
            stored.append({"sha256": digest, "stored": target.relative_to(PACKAGE).as_posix(),
                           "recovery_basis": basis, "references": references})
    report = {"schema": "fixture-source-recovery-v1", "_meta": "Hash-exact recovery; source only; no source execution",
              "passed": not missing, "missing": missing, "sources": stored,
              "recovery_script_identity": file_identity(Path(__file__))}
    write_new_json(PACKAGE / "evidence/source_recovery_v1.json", report)
    print(f"passed={not missing} exact_source_versions={len(stored)} missing={missing}")
    return 0 if not missing else 1


if __name__ == "__main__":
    raise SystemExit(main())
