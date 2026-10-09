"""Exercise the guard in an isolated temporary repository, never the real index."""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import subprocess
import tempfile
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
PROJECT = TOOLS.parents[2]
LOCAL = TOOLS.parent / ".local"


def main():
    LOCAL.mkdir(parents=True, exist_ok=True)
    if not LOCAL.resolve().is_relative_to(PROJECT.resolve()):
        raise SystemExit("Fixture directory escaped the project")
    spec = importlib.util.spec_from_file_location("guard", TOOLS / "check_repository.py")
    guard = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(guard)
    with tempfile.TemporaryDirectory(prefix="guard-test-", dir=LOCAL) as directory:
        root = Path(directory).resolve()
        if not root.is_relative_to(LOCAL.resolve()):
            raise SystemExit("Fixture target escaped the local test directory")
        guard.PROJECT = root
        guard.HOME = root / "catalogue"
        (guard.HOME / "catalog").mkdir(parents=True)
        (guard.HOME / "catalog/authored_controls.json").write_text(json.dumps({"controls": []}), encoding="utf-8")
        guard.git("init", "--initial-branch=main")
        def test(filename, blob, passes):
            (root / filename).write_bytes(blob)
            guard.git("add", "--", filename)
            failed = False
            with contextlib.redirect_stdout(io.StringIO()):
                try:
                    guard.check_staged()
                except SystemExit:
                    failed = True
            if failed == passes:
                raise AssertionError("Wrong guard result: " + filename)
            guard.git("rm", "--cached", "--quiet", "--", filename)
        test("good.txt", b"Useful source documentation\n", True)
        test(".env", b"EXAMPLE=1\n", False)
        test("private.txt", b"-----BEGIN " + b"PRIVATE KEY-----\nfixture\n", False)
        test("binary.txt", b"a\0b", False)
        test("large.txt", b"x" * (guard.LIMIT + 1), False)
        test("range rough side descriptions.ods", b"not an LFS pointer\n", False)
        test("range rough side descriptions.ods", guard.LFS_HEADER + b"oid sha256:" + b"a" * 64 + b"\nsize 100\n", True)
    print("Guard tests passed: ordinary text, sensitive path, private key, binary, size, invalid and valid LFS pointer.")


if __name__ == "__main__":
    main()
