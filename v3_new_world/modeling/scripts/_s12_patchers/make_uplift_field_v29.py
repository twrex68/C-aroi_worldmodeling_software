"""Bind verified post-table retry to the installed Stage C import line.

REUSE CHECK: searched Stage C v26-v28, source-support v7-v9 and runner v23.
v28 already imports the approved source and calls retry preflight. Extend only
that opt-in call with exact profile/producer identity; default terrain math
is unchanged. See CODE_INTEGRATION_RECORD_2026-10-19.md.
"""
from hashlib import sha256
import os
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "l3_uplift_field_v28.py"
TARGET = SCRIPTS / "l3_uplift_field_v29.py"
EXPECTED = "9853f14b3759d056fb3b2d4aaca0c7d68191b1a3433f355d3b46af1c1d3939cb"


def replace_once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit(f"REFUSED: expected one occurrence of {old[:70]!r}")
    return body.replace(old, new, 1)


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: Stage C v28 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = replace_once(body, "import l3_source_support_v8 as NATIVE_SOURCE",
                        "import l3_source_support_v9 as NATIVE_SOURCE")
    body = replace_once(body,
        '''            f"{a.slug}_uplift_table.json")
        with np.load(part_file, allow_pickle=False) as partition:''',
        '''            f"{a.slug}_uplift_table.json", NATIVE_SOURCE._identity(profile),
            Path(__file__).name)
        with np.load(part_file, allow_pickle=False) as partition:''')
    if TARGET.exists() and TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: Stage C v29 exists with different content")
    if not TARGET.exists():
        temporary = TARGET.with_name(TARGET.name + ".tmp")
        with temporary.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(body)
            stream.flush()
            os.fsync(stream.fileno())
        if temporary.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: Stage C v29 temporary write failed readback")
        os.replace(temporary, TARGET)
    if TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: Stage C v29 final write failed readback")
    print("Stage C v29 sha256", sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
