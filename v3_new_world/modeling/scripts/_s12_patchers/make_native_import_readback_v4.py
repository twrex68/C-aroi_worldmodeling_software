"""Repair the complete-source sample comparison on the existing checker line.

REUSE CHECK: native_import_restart_readback_20261025_v3.py already verifies
tile coverage, owner/provenance, all 50 field hashes and delayed reads. Its
sample comparison alone treats identical NaNs as unequal. This parent-pinned
version compares sample dtype, shape and bytes; v2 bounded logic is unchanged.
"""
import ast
from hashlib import sha256
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "_scratch/native_import_restart_readback_20261025_v3.py"
TARGET = SCRIPTS / "_scratch/native_import_restart_readback_20261025_v4.py"
EXPECTED = "4234e7cdb03ec4f9ea2c4d835b5c838a000942b09bf245c1de47709ada37e04f"


def once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit("REFUSED: unexpected v3 checker edit site")
    return body.replace(old, new, 1)


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: checker v3 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = once(body,
        '"""Native source readback v3: bounded proof plus full-source check.',
        '"""Native source readback v4: exact-byte physical source samples.\n'
        'REUSE CHECK: v3 owns complete-field and delayed verification; the\n'
        'only changed executable check handles identical NaN payloads.\n\n'
        'Native source readback v3: bounded proof plus full-source check.')
    body = once(body,
        '                if not np.array_equal(array[y0:y1, x0:x1], original):\n'
        '                    raise ValueError("Native source tile differs in imported field: " + name)',
        '                saved = array[y0:y1, x0:x1]\n'
        '                if (saved.shape != original.shape or saved.dtype != original.dtype\n'
        '                        or saved.tobytes(order="C") != original.tobytes(order="C")):\n'
        '                    raise ValueError("Native source tile differs in imported field: " + name)')
    ast.parse(body, filename=str(TARGET))
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: checker v4 exists with different content")
    else:
        tmp = TARGET.with_name(TARGET.name + ".tmp")
        with tmp.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(body); stream.flush()
        tmp.replace(TARGET)
    print(sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
