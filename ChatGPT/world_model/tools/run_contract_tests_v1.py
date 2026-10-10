"""Run bounded synthetic contracts and preserve a new evidence record."""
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
from world_model.safe_io import file_identity, write_new_json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    if args.report.exists():
        parser.error("Evidence exists; choose a fresh version")
    started = time.perf_counter()
    output = io.StringIO()
    suite = unittest.defaultTestLoader.discover(str(PACKAGE / "tests"))
    result = unittest.TextTestRunner(stream=output, verbosity=2).run(suite)
    doc = {"schema": "contract-test-report-v1", "_meta": "run_contract_tests_v1; small synthetic fixtures; no production model run",
           "written_utc": datetime.now(timezone.utc).isoformat(), "passed": result.wasSuccessful(),
           "tests_run": result.testsRun, "failures": [(str(t), reason) for t, reason in result.failures],
           "errors": [(str(t), reason) for t, reason in result.errors],
           "skipped": [(str(t), reason) for t, reason in result.skipped],
           "output": output.getvalue(), "seconds": time.perf_counter() - started,
           "code_identity": [{"path": p.relative_to(PACKAGE).as_posix(), **file_identity(p)}
                             for p in sorted(PACKAGE.rglob("*.py"))],
           "command": sys.argv, "python": sys.version, "platform": platform.platform()}
    write_new_json(args.report, doc)
    print(output.getvalue())
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
