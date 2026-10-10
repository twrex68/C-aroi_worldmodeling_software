"""Bounded contracts/Windows fixtures with exact snapshots and raw observations."""
import argparse
from datetime import datetime, timezone
import io
from pathlib import Path
import platform
import sys
import time
import unittest

PACKAGE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE.parent))
from world_model.provenance import snapshot_config, snapshot_source
from world_model.safe_io import file_identity, write_new_json


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    if args.report.exists():
        parser.error("Evidence exists; choose a fresh version")
    started = time.perf_counter()
    sources = sorted(p for p in PACKAGE.rglob("*.py") if "source_store" not in p.parts)
    configs = sorted((PACKAGE / "profiles").glob("*.json"))
    code_identity, input_identity = [], []
    for files, snapshot, records, store in ((sources, snapshot_source, code_identity, "source_store"),
                                           (configs, snapshot_config, input_identity, "config_store")):
        for path in files:
            row = snapshot(path, PACKAGE / "evidence" / store)
            row["path"] = path.relative_to(PACKAGE).as_posix()
            row["stored"] = Path(row["stored"]).relative_to(PACKAGE).as_posix()
            records.append(row)
    output = io.StringIO()
    suite = unittest.defaultTestLoader.discover(str(PACKAGE / "tests"))
    result = unittest.TextTestRunner(stream=output, verbosity=2).run(suite)
    changed = [row["path"] for row in code_identity + input_identity
               if file_identity(PACKAGE / row["path"]) != {"sha256": row["sha256"], "bytes": row["bytes"]}]
    observations = [item for name, module in sorted(sys.modules.items()) if name.startswith("test_")
                    for item in getattr(module, "OBSERVATIONS", [])]
    passed = result.wasSuccessful() and not changed
    doc = {"schema": "contract-test-report-v3", "_meta": "Synthetic Windows mechanics; source/config snapshots; no physical model run",
           "written_utc": datetime.now(timezone.utc).isoformat(), "passed": passed, "tests_run": result.testsRun,
           "failures": [(str(t), reason) for t, reason in result.failures], "errors": [(str(t), reason) for t, reason in result.errors],
           "skipped": [(str(t), reason) for t, reason in result.skipped], "changed_during_run": changed,
           "output": output.getvalue(), "seconds": time.perf_counter() - started,
           "code_identity": code_identity, "input_identity": input_identity, "observations": observations,
           "command": sys.argv, "python": sys.version, "platform": platform.platform()}
    write_new_json(args.report, doc)
    print(output.getvalue())
    print(f"passed={passed} source_snapshots={len(code_identity)} observations={len(observations)}")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
