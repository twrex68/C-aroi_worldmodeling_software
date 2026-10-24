"""Keep review-only design-target context sparse outside its valid tile.

REUSE CHECK: v11's review-window writer is the existing same-line asset.
The verified tile supplies exact design targets within its valid window;
outside it, D46 forbids use. The duplicate full-sheet inherited z_start would
add roughly 99 MB compressed and breach the approved 256 MiB output cap.
Change only that invalid-outside-window placeholder, not source or model math.
"""
import hashlib
import os
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SOURCE = HERE / "l3_source_support_v11.py"
TARGET = HERE / "l3_source_support_v12.py"
EXPECTED = "d7f3e50df2ad7157e23d01868db8e186b60711a0a12912df00c9ae2f8e15d05e"


def main():
    raw = SOURCE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: source-support v11 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    old = '''                elif key == 'source_design_target_m':
                    full = base['z_start']'''
    new = '''                elif key == 'source_design_target_m':
                    # The full-grid review field is invalid outside its one tile.
                    # Avoid a second dense inherited height array there.
                    full = np.zeros(shape, dtype=tile[key].dtype)'''
    if body.count(old) != 1:
        raise SystemExit("REFUSED: unexpected design-target placeholder")
    body = body.replace(old, new, 1)
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: source-support v12 exists with different content")
    else:
        temporary = TARGET.with_name(TARGET.name + ".tmp")
        with temporary.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(body)
            stream.flush()
            os.fsync(stream.fileno())
        if temporary.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: source-support v12 temporary readback")
        os.replace(temporary, TARGET)
    if TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: source-support v12 final readback")
    print("source-support v12 sha256", hashlib.sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
