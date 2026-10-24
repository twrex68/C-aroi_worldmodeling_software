"""Allow only lossless baseline dtype widening in review-window overlays.

REUSE CHECK: v10 is the same-line verified-window writer and failed its first
authentic fixture because the inherited full LP field stores seven core arrays
in narrower dtypes than the verified Carry. Keep v10 as failure evidence;
change only its review-window dtype gate and copy. No terrain math changes.
"""
import hashlib
import os
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SOURCE = HERE / "l3_source_support_v10.py"
TARGET = HERE / "l3_source_support_v11.py"
EXPECTED = "f460e05509711390794d563779a0a46f6a47964290c86a5c8122e07f9798f9a0"


def once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit("REFUSED: unexpected v10 dtype patch point")
    return body.replace(old, new, 1)


def main():
    raw = SOURCE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: source-support v10 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = once(body,
        '''            if base[key].shape != shape or base[key].dtype != tile[key].dtype:
                raise ValueError('Base Stage C field registration: ' + key)''',
        '''            if (base[key].shape != shape or
                    not np.can_cast(base[key].dtype, tile[key].dtype, casting='safe')):
                raise ValueError('Base Stage C field registration: ' + key)''')
    body = once(body,
        '''                if full.dtype != tile[key].dtype:
                    raise ValueError('Window field dtype mismatch: ' + key)
                full[win] = tile[key]''',
        '''                if not np.can_cast(full.dtype, tile[key].dtype, casting='safe'):
                    raise ValueError('Unsafe window field dtype: ' + key)
                if full.dtype != tile[key].dtype:
                    full = full.astype(tile[key].dtype)
                full[win] = tile[key]''')
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: source-support v11 exists with different content")
    else:
        temporary = TARGET.with_name(TARGET.name + ".tmp")
        with temporary.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(body)
            stream.flush()
            os.fsync(stream.fileno())
        if temporary.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: source-support v11 temporary readback")
        os.replace(temporary, TARGET)
    if TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: source-support v11 final readback")
    print("source-support v11 sha256", hashlib.sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
