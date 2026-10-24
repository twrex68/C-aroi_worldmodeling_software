"""Select safe-widening source-support v11 for review-only Stage C windows.

REUSE CHECK: Stage C v30 already has the exact tile branch and its default
v29 computation body; extend it to v31 with only the window helper selector.
The original full-native v9 importer remains unchanged.
"""
import hashlib
import os
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SOURCE = HERE / "l3_uplift_field_v30.py"
TARGET = HERE / "l3_uplift_field_v31.py"
EXPECTED = "60c32e02530effd11176ef31e38428a617998689687f313db5c75e7a10a2a07b"


def main():
    raw = SOURCE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: Stage C v30 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    old = "import l3_source_support_v10 as WINDOW_SOURCE"
    if body.count(old) != 1:
        raise SystemExit("REFUSED: unexpected review-window helper selector")
    body = body.replace(old, "import l3_source_support_v11 as WINDOW_SOURCE", 1)
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: Stage C v31 exists with different content")
    else:
        temporary = TARGET.with_name(TARGET.name + ".tmp")
        with temporary.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(body)
            stream.flush()
            os.fsync(stream.fileno())
        if temporary.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: Stage C v31 temporary readback")
        os.replace(temporary, TARGET)
    if TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: Stage C v31 final readback")
    print("Stage C v31 sha256", hashlib.sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
