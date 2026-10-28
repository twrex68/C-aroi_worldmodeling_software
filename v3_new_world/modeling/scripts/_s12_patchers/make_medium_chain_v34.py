"""Regenerate the parent-pinned R149 recovery-only runner.

REUSE CHECK: v33 supplies the frozen scientific command and owner contract;
owner v3 already supplies retained-work resume and resource limits. This patch
adds only verified classification of the recorded host restart and an aggregate
wall stop. It changes no terrain producer or C34 source.
"""

import hashlib
from pathlib import Path
import shutil
import subprocess


HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent
PROJECT = SCRIPTS.parents[2]
PARENT = SCRIPTS / "c1_s12_medium_chain_v33.py"
TARGET = SCRIPTS / "c1_s12_medium_chain_v34.py"
PATCH = HERE / "medium_chain_v34.patch"
PARENT_SHA = "5b4a9c726b52498753d0b510e6124bab4f3efd10966d641e3604cbcccf252219"
PATCH_SHA = "d413d85bb8c1f712293b542fe0be7083862202260a63ab3ea8aef39e25d037f0"
TARGET_SHA = "0279fc4da3c9307a6f96ec1d9d9236c18be90e001eee1a0097143f3195e73bd5"


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    if digest(PARENT) != PARENT_SHA or digest(PATCH) != PATCH_SHA:
        raise SystemExit("HOLD: v34 pinned parent or patch differs")
    if TARGET.exists():
        if digest(TARGET) != TARGET_SHA:
            raise SystemExit("HOLD: v34 target exists with different bytes")
        print("v34 already matches pinned target")
        return
    shutil.copyfile(PARENT, TARGET)
    p = subprocess.run(["git", "apply", "--whitespace=nowarn", str(PATCH)],
                       cwd=PROJECT, capture_output=True, text=True)
    if p.returncode:
        TARGET.unlink()
        raise SystemExit("HOLD: v34 patch failed: " + p.stderr[-600:])
    if digest(TARGET) != TARGET_SHA:
        raise SystemExit("HOLD: v34 generated target hash differs")
    print("v34 generated from pinned v33 and patch")


if __name__ == "__main__":
    main()
