"""Point the held installed-line runner at the stricter completion helper.

REUSE CHECK (18 October 2026): searched the code inventory, registry, S13
handoff and scripts for runner/completion calls. c1_s12_medium_chain_v14.py is
the existing runner and s13_complete_v3.py is its same-line helper repair.
No alternate launcher, producer or scientific gate is introduced.
"""
from hashlib import sha256
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "c1_s12_medium_chain_v14.py"
TARGET = SCRIPTS / "c1_s12_medium_chain_v15.py"
EXPECTED = "08891885be118d049527e10da44f0c962dc80b807e078d1ee51d21fd4145691c"


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: v14 parent differs from pinned source")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    old = "import s13_complete_v2 as COMPLETE"
    if body.count(old) != 1:
        raise SystemExit("REFUSED: completion import anchor changed")
    body = body.replace(old, "import s13_complete_v3 as COMPLETE")
    old = "c1_s12_medium_chain_v14.py — held exact stage completion lineage from v13."
    if body.count(old) != 1:
        raise SystemExit("REFUSED: runner title anchor changed")
    body = body.replace(old, "c1_s12_medium_chain_v15.py — held acceptance bundle binding from v14.")
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: v15 target exists with different content")
    else:
        TARGET.write_text(body, encoding="utf-8", newline="\n")
    print(f"v15 sha256 {sha256(TARGET.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
