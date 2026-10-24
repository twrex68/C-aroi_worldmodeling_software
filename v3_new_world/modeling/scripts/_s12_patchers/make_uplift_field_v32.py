"""Select sparse review-window source-support v12 in the Stage C line.

REUSE CHECK: Stage C v31 already has the bounded verified window branch;
only the helper selector changes. The full-native v9 import and the default
terrain computation remain exact.
"""
import hashlib
import os
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SOURCE = HERE / "l3_uplift_field_v31.py"
TARGET = HERE / "l3_uplift_field_v32.py"
EXPECTED = "62cf679a466489f6e26d60f68bdcd46d11a387ae5f7d3e141bd48101df974ffa"


def main():
    raw = SOURCE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: Stage C v31 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    old = "import l3_source_support_v11 as WINDOW_SOURCE"
    if body.count(old) != 1:
        raise SystemExit("REFUSED: unexpected review-window helper selector")
    body = body.replace(old, "import l3_source_support_v12 as WINDOW_SOURCE", 1)
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: Stage C v32 exists with different content")
    else:
        temporary = TARGET.with_name(TARGET.name + ".tmp")
        with temporary.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(body)
            stream.flush()
            os.fsync(stream.fileno())
        if temporary.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: Stage C v32 temporary readback")
        os.replace(temporary, TARGET)
    if TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: Stage C v32 final readback")
    print("Stage C v32 sha256", hashlib.sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
