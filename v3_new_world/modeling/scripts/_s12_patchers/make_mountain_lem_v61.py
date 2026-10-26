"""Bind the opt-in lone roughness budget to Stage D tile identities.

REUSE CHECK: v60 owns the corrected source preparation, tile plan and durable
checkpoints. This parent-pinned version changes only the opt-in signature;
its terrain arithmetic and flag-off path remain unchanged.
"""
import ast
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SOURCE = HERE / "l3_mountain_lem_v60.py"
TARGET = HERE / "l3_mountain_lem_v61.py"
EXPECTED = "00cdd9fe52ad6f14881aec4908ac51076149023fc9498368a89f9c644b8d172a"


def once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit("REFUSED: v60 signature anchor changed")
    return body.replace(old, new, 1)


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: v60 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = once(body, "#!/usr/bin/env python3\n",
                "#!/usr/bin/env python3\n"
                "# REUSE CHECK: v60 owns the lone height budget; v61 adds its\n"
                "# opt-in identity to every tile checkpoint signature.\n")
    body = once(body,
                "    if a.prefix_steps is not None:\n"
                "        sig += f'|prefix53:{a.prefix_steps}:incomplete'\n"
                "    # v55 appends its signature only on a tile whose prepared-start input changed.",
                "    if a.prefix_steps is not None:\n"
                "        sig += f'|prefix53:{a.prefix_steps}:incomplete'\n"
                "    if a.lone_roughness_budget:\n"
                "        sig += '|lrb61:height'\n"
                "    # v55 appends its signature only on a tile whose prepared-start input changed.")
    ast.parse(body, filename=str(TARGET))
    if TARGET.exists() and TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: v61 exists with different content")
    if not TARGET.exists():
        with TARGET.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(body)
            stream.flush()
    print(sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
